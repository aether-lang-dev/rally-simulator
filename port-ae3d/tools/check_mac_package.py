"""Test the shipped ZIP with a fresh home and no Homebrew search paths."""
import os
from pathlib import Path
import subprocess
import tempfile

from check_views import check

BUILD = Path(__file__).resolve().parents[1] / 'build'
ZIP = BUILD / 'dist/Rally-Simulator-macOS-arm64.zip'


def verify(app):
    subprocess.run(['codesign', '--verify', '--deep', '--strict', app], check=True)


def main():
    with tempfile.TemporaryDirectory(prefix='Rally package ') as temp:
        root = Path(temp)
        subprocess.run(['ditto', '-x', '-k', ZIP, root], check=True)
        app = root / 'Rally Simulator.app'
        verify(app)
        if list(app.rglob('*.cache')):
            raise RuntimeError('Local cache was archived')
        game = app / 'Contents/MacOS/rally'
        env = dict(PATH='/usr/bin:/bin', HOME=temp, TMPDIR=temp, RALLY_PROFILE='1',
                   AE3D_START_TIMES='1', AE3D_FRAMES='8')
        for view in (3, 1, 2, 4, 5):
            frame = root / f'view-{view}.png'
            trial = dict(env, RALLY_VIEW=str(view), AE3D_SNAPSHOT=str(frame))
            if view == 3:
                trial['DYLD_PRINT_LIBRARIES'] = '1'
            log = subprocess.check_output([game], cwd='/', env=trial, text=True,
                                          stderr=subprocess.STDOUT, timeout=90)
            if 'ae3d: Vulkan on' not in log or not frame.is_file():
                raise RuntimeError(log)
            if view == 3:
                for library in ('libglfw.3', 'libvulkan.1', 'libMoltenVK'):
                    if f'Contents/Frameworks/{library}.dylib' not in log:
                        raise RuntimeError(f'Missing bundled {library}')
                if '/opt/homebrew/' in log:
                    raise RuntimeError('Homebrew library loaded')
            print(view, next(line for line in log.splitlines() if line.startswith('startup frame 2')))
        check(root)
        # Exercise Launch Services with a bounded lifetime as well.
        shot = root / 'finder.png'
        subprocess.run(['open', '-n', '-W', '--env', 'AE3D_FRAMES=8', '--env',
                        f'AE3D_SNAPSHOT={shot}', '--env', f'HOME={temp}', app],
                       check=True, timeout=90)
        if not shot.is_file():
            raise RuntimeError('No Launch Services snapshot')
        verify(app)
        print('Launch Services, bundled libraries and signature passed')


if __name__ == '__main__':
    main()
