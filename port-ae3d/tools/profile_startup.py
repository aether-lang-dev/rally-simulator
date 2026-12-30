"""Prepare the local Vulkan cache or measure startup with warm or empty caches."""
import argparse
import os
from pathlib import Path
import statistics
import subprocess
import tempfile

BUILD = Path(__file__).resolve().parents[1] / "build"


def measure(game, cache=None, prime=False):
    # Never trigger an inherited recording or snapshot during a build.
    env = {k: v for k, v in os.environ.items() if not k.startswith(("RALLY_", "AE3D_"))}
    if cache is not None:
        env["AE3D_PIPELINE_CACHE"] = str(cache)
    elif "AE3D_PIPELINE_CACHE" in os.environ:
        env["AE3D_PIPELINE_CACHE"] = os.environ["AE3D_PIPELINE_CACHE"]
    env.update(AE3D_API="vulkan", AE3D_START_TIMES="1", RALLY_PROFILE="1",
               RALLY_BENCH="0", RALLY_LAP_TEST="0", AE3D_FRAMES="8",
               RALLY_QUALITY="2", RALLY_VIEW="3")
    if prime:
        env.update(AE3D_HIDDEN="1", AE3D_AUDIO="0", AE3D_FRAMES="3")
    output = subprocess.check_output([game], env=env, text=True,
                                     stderr=subprocess.STDOUT, timeout=30)
    if cache is not None and not (cache.is_file() and cache.stat().st_size > 32):
        raise RuntimeError(f"No Vulkan cache written to {cache}\n{output}")
    times = {}
    for line in output.splitlines():
        if " ms  the pipelines made" in line:
            times["pipelines"] = float(line.split()[1])
        if line.startswith("startup scene_ms "):
            times["scene"] = float(line.split()[-1])
        if line.startswith("startup update_ms "):
            times["first update"] = float(line.split()[-1])
        if line.startswith("startup frame 2 "):
            times["ready"] = float(line.split()[-1])
    if "ready" not in times or "first update" not in times or "scene" not in times:
        raise RuntimeError(f"Missing startup markers from {game}\n{output}")
    return times


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prime", action="store_true", help="prepare this machine's build cache silently")
    mode.add_argument("--pipelines", action="store_true", help="compare empty and build-primed caches")
    mode.add_argument("--baseline", type=Path, help="older executable beside build/rally")
    parser.add_argument("--runs", type=int, default=7)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    games = [BUILD / "rally"]
    if args.prime:
        cache = BUILD / "ae3d_pipelines.cache"
        measure(games[0], cache, prime=True)
        print(f"Prepared local Vulkan cache ({cache.stat().st_size} bytes)")
        return
    if args.pipelines:
        samples = {"empty": [], "primed": []}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            measure(games[0], root / "seed", prime=True)
            for i in range(args.runs):
                for name in (("empty", "primed") if i % 2 == 0 else ("primed", "empty")):
                    cache = root / f"{name}-{i}"
                    if name == "primed":
                        cache.write_bytes((root / "seed").read_bytes())
                    row = measure(games[0], cache)
                    samples[name].append(row)
                    print(name, row, flush=True)
        for name, rows in samples.items():
            summary(name, rows)
        return
    if args.baseline:
        games.append(args.baseline.resolve())
    samples = {game: [] for game in games}
    for game in games:
        measure(game)  # Prime pipeline and filesystem caches outside the trial.
    for i in range(args.runs):
        for game in (games if i % 2 == 0 else reversed(games)):
            row = measure(game)
            samples[game].append(row)
            print(game.name, row, flush=True)
    for game, rows in samples.items():
        summary(game.name, rows)


def summary(name, rows):
    print(name, "median ms", {k: round(statistics.median(r[k] for r in rows), 2)
                             for k in rows[0]})


if __name__ == "__main__":
    main()
