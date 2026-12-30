"""Exercise a read-only Mac install with two empty user caches."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

BUILD = Path(__file__).resolve().parents[1] / "build"


def launch(game, home, prepare=False, view=3):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("RALLY_", "AE3D_"))}
    env.update(HOME=str(home), RALLY_VIEW=str(view), AE3D_API="vulkan", AE3D_START_TIMES="1", RALLY_PROFILE="1",
               AE3D_FRAMES="8", MVK_CONFIG_LOG_LEVEL="3", MVK_CONFIG_PERFORMANCE_TRACKING="1",
               MVK_CONFIG_ACTIVITY_PERFORMANCE_LOGGING_STYLE="2")
    command = [game, "--prepare-vulkan"] if prepare else [game]
    log = subprocess.check_output(command, env=env, text=True, stderr=subprocess.STDOUT, timeout=30)
    cache = home / "Library/Caches/RallySimulator/ae3d_pipelines.cache"
    if not cache.exists() or cache.stat().st_size <= 32:
        raise RuntimeError(f"No local pipeline cache\n{log}")

    def number(pattern):
        match = re.search(pattern, log)
        if not match:
            raise RuntimeError(f"Missing {pattern}\n{log}")
        return int(match[1])

    loaded = number(r"started from (\d+) bytes")
    converted = number(r"Convert SPIR-V to MSL source code.*count: (\d+)")
    screens = number(r"startup loading_frames (\d+)")
    print(home.name, "prepared" if prepare else f"view {view}",
          f"{loaded} bytes loaded, {converted} conversions, {screens} loading frames")
    return loaded, converted, screens


def main():
    if sys.platform != "darwin":
        raise SystemExit("Requires a Mac desktop with MoltenVK")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        app = root / "Forest Rally"
        app.mkdir()
        game = app / "rally"
        shutil.copy2(BUILD / "rally", game)
        for name in ("art", "effects", "resources"):
            (app / name).symlink_to(BUILD / name)
        app.chmod(0o555)
        try:
            for name in ("direct", "installer"):
                home = root / name
                home.mkdir()
                prepare = name == "installer"
                loaded, converted, screens = launch(game, home, prepare)
                if loaded or not converted or bool(screens) == prepare:
                    raise RuntimeError("Unexpected first-run cache or loading screen")
                for view in range(1, 6) if prepare else (3,):
                    loaded, converted, screens = launch(game, home, view=view)
                    if not loaded or converted or screens:
                        raise RuntimeError("Subsequent launch did not reuse prepared shaders")
        finally:
            app.chmod(0o755)


if __name__ == "__main__":
    main()
