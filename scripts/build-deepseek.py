"""Build reproducible, public DeepSeek Harness downloads for the plugin page."""
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def build(key, environment, region):
    output = ROOT / 'dist' / f'creatly-canvas-{key}.zip'
    output.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        package = Path(temp) / 'creatly-canvas'
        subprocess.run([sys.executable, str(ROOT / 'scripts/configure-environment.py'),
                        environment, '--region', region, '--client', 'deepseek',
                        '--output', str(package)], check=True)
        with ZipFile(output, 'w') as archive:
            for path in sorted(package.rglob('*')):
                if path.is_file():
                    entry = ZipInfo(path.relative_to(temp).as_posix())
                    entry.external_attr = 0o100644 << 16
                    archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    print(output)


if __name__ == '__main__':
    for branch in ('dev', 'test', 'main'):
        build(branch, branch, 'cn')
    build('main-global', 'main', 'global')
