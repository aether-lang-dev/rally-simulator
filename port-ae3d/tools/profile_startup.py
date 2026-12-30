"""Time warm Vulkan launches, alternating candidate and optional baseline."""
import argparse
import os
from pathlib import Path
import statistics
import subprocess

BUILD = Path(__file__).resolve().parents[1] / "build"


def measure(game):
    env = os.environ.copy()
    for key in ("RALLY_CAPTURE_TICKS", "AE3D_TICK", "AE3D_PROFILE"):
        env.pop(key, None)
    env.update(AE3D_API="vulkan", AE3D_START_TIMES="1", RALLY_PROFILE="1",
               RALLY_BENCH="0", RALLY_LAP_TEST="0", AE3D_FRAMES="8",
               RALLY_QUALITY="2", RALLY_VIEW="3")
    output = subprocess.check_output([game], env=env, text=True,
                                     stderr=subprocess.STDOUT, timeout=30)
    times = {}
    for line in output.splitlines():
        if line.startswith("startup scene_ms "):
            times["scene"] = float(line.split()[-1])
        if line.startswith("startup update_ms "):
            times["first update"] = float(line.split()[-1])
        if line.startswith("startup frame 2 "):
            times["ready"] = float(line.split()[-1])
    if len(times) != 3:
        raise RuntimeError(f"Missing startup markers from {game}\n{output}")
    return times


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="older executable beside build/rally")
    parser.add_argument("--runs", type=int, default=7)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    games = [BUILD / "rally"]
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
        print(game.name, "median ms from main",
              {k: round(statistics.median(r[k] for r in rows), 2) for k in rows[0]})


if __name__ == "__main__":
    main()
