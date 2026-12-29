#!/usr/bin/env python3
"""Run the native game through a mixed-camera lap and a grass recovery."""
import math
import os
from pathlib import Path
import subprocess
import sys
import time

BUILD = Path(__file__).resolve().parents[1] / "build"


def rss_kib(pid):
    """Return Linux high-water RSS or a current macOS sample in KiB."""
    try:
        if sys.platform == "darwin":
            sample = subprocess.run(
                ["/bin/ps", "-o", "rss=", "-p", str(pid)],
                capture_output=True, text=True)
            return int(sample.stdout.strip() or "0")
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1])
    except (OSError, ValueError):
        # The process may exit between poll and sampling. Only poll
        # determines when the run is complete.
        pass
    return 0


def trial(mode, name):
    log = BUILD / f"profile-{name}.log"
    env = os.environ.copy()
    for key in ("AE3D_TICK", "AE3D_FRAMES", "RALLY_CAPTURE_TICKS"):
        env.pop(key, None)
    env.update(RALLY_PROFILE="1", RALLY_BENCH="0", RALLY_LAP_TEST=str(mode),
               AE3D_START_TIMES="1", RALLY_QUALITY=env.get("RALLY_QUALITY", "2"))
    # Keep engine CPU and GPU sections for the slowest frames, including
    # early stalls after the two startup swaps. Allow uninstrumented runs.
    env.setdefault("AE3D_PROFILE", "1")
    env.setdefault("AE3D_PROFILE_FROM", "2")
    env.setdefault("AE3D_PROFILE_WORST", "5")
    peak = 0
    deadline = time.monotonic() + 240
    with log.open("w") as out, subprocess.Popen(
            [BUILD / "rally"], env=env, stdout=out, stderr=subprocess.STDOUT) as game:
        try:
            while game.poll() is None:
                if time.monotonic() > deadline:
                    raise SystemExit(f"Timed out, inspect {log}")
                peak = max(peak, rss_kib(game.pid))
                time.sleep(0.1)
        finally:
            if game.poll() is None:
                game.kill()
        if game.wait():
            raise SystemExit(f"Game failed, inspect {log}")
    kind = "sampled peak" if sys.platform == "darwin" else "peak"
    memory = f"{peak/1024:.1f} MiB" if peak else "unavailable"
    print(f"{name}  {kind} RSS {memory}  {log}")
    report(log.read_text().splitlines(), mode)


def cadence(window):
    if not window:
        return "n/a"
    return f"{len(window)*1000/sum(f[0] for f in window):.1f}"


def report(lines, mode):
    audio = []
    samples = []
    finish = None
    for line in lines:
        if line.startswith("startup "):
            print(line)
        if line.startswith("audio device "):
            fields = line.split()
            audio.append(dict(zip(fields[1::2], fields[2::2])))
        if line.startswith("sample "):
            _, ms, ticks, view, distance, lateral = line.split()
            samples.append((float(ms), int(ticks), int(view), float(distance), float(lateral)))
        if line.startswith("finish "):
            finish = list(map(float, line.split()[1:]))
    if not finish or len(samples) < 3 or samples[0][1] != 0 or samples[0][3] != 0:
        raise SystemExit("Missing finish or driving clock started before first presentation")
    if audio:
        live = sum(row["device"] == "true" for row in audio)
        playing = sum(all(row[k] == "true" for k in ("synth", "wind", "blade")) for row in audio)
        underruns = max(int(row["underruns"]) for row in audio)
        print(f"Audio samples {len(audio)}, live device {live}, all sources playing {playing}, "
              f"underrun frames {underruns}")
    # Update N measures the cost of displaying the view selected at N-1.
    frames = [(cur[0], cur[1], prev[2], prev[3]) for prev, cur in zip(samples, samples[1:])]
    times = sorted(f[0] for f in frames)
    seconds = sum(times) / 1000
    ticks = sum(f[1] for f in frames)
    print(f"{seconds:.2f} s  {len(frames)/seconds:.1f} FPS  {ticks/seconds:.3f} Hz")
    print("Frame time (ms)", "  ".join(
        f"p{p} {times[math.ceil(len(times)*p/100)-1]:.1f}" for p in (50, 95, 99)))
    for view in sorted({f[2] for f in frames}):
        subset = [f[0] for f in frames if f[2] == view]
        print(f"View {view}  {len(subset)*1000/sum(subset):.1f} FPS  worst {max(subset):.1f} ms")
    worst = max(frames)
    print(f"Worst {worst[0]:.1f} ms in view {worst[2]} at {worst[3]:.0f} m")
    for line in lines:
        if line.startswith("slow 1 ") and ("frame=" in line or
                line.startswith(("slow 1 vulkan:", "slow 1 frame: simulation:",
                                 "slow 1 gpu: scene:"))):
            print(line.split(" mean=")[0])
    elapsed = 0.0
    for i, (ms, _, view, distance) in enumerate(frames):
        if ms >= 100:
            before = cadence(frames[max(0, i-60):i])
            after = cadence(frames[i+1:i+61])
            print(f"Stall at {elapsed:.2f} s, view {view}, {distance:.0f} m, "
                  f"{ms:.1f} ms, FPS before {before}, after {after}")
        elapsed += ms / 1000
    windows = [int(line.split()[1]) for line in lines if line.startswith("rally: ")]
    if windows:
        print(f"Lowest reported interval {min(windows)} FPS")
    switches = [b[0] for a, b in zip(frames, frames[1:]) if a[2] != b[2]]
    if switches:
        print(f"{len(switches)} camera changes, slowest first frame {max(switches):.1f} ms")
    if abs(ticks - seconds*240) > 1.1:
        raise SystemExit("Simulation clock drift exceeds one tick")
    if mode == 1:
        if finish[0] <= 0 or {f[2] for f in frames} != {1, 2, 3}:
            raise SystemExit("Incomplete mixed-camera lap")
    else:
        offset = max(abs(s[4]) for s in samples)
        print(f"Peak lateral offset {offset:.2f} m, ended at {finish[1]:.2f} m")
        if offset < 3.7 or abs(finish[1]) > 2.75:
            raise SystemExit("Grass recovery failed")


if __name__ == "__main__":
    trial(1, "lap")
    trial(2, "grass")
