#!/usr/bin/env python3
"""Build a standalone Codex / OpenAI Plugins Directory upload directory and ZIP."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import shutil
import struct
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('configure_environment', ROOT / 'scripts/configure-environment.py')
environment_config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(environment_config)

MAX_ICON_BYTES = 5 * 1024 * 1024


def snapshot(directory):
    return {p.relative_to(directory).as_posix(): p.read_bytes()
            for p in directory.rglob('*') if p.is_file()}


def _validate_relative_path(directory, relative, label):
    if not isinstance(relative, str) or not relative.startswith('./') or '..' in Path(relative).parts:
        raise ValueError(f'{label} must be a ./-prefixed relative path inside the plugin root.')
    target = (directory / relative).resolve()
    if not target.is_relative_to(directory.resolve()) or not target.exists():
        raise ValueError(f'{label} target does not exist inside plugin root: {relative}')
    return target


def _validate_png_icon(path, label):
    data = path.read_bytes()
    if len(data) > MAX_ICON_BYTES:
        raise ValueError(f'{label} exceeds 5 MiB limit.')
    if len(data) < 33 or data[:16] != b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR':
        raise ValueError(f'{label} must be a PNG with an IHDR header.')
    width, height = struct.unpack('>II', data[16:24])
    if width != height or min(width, height) < 48:
        raise ValueError(f'{label} must be square and at least 48x48 pixels.')


def validate_submission(directory):
    directory = Path(directory).resolve()
    manifest_path = directory / '.codex-plugin/plugin.json'
    if not manifest_path.is_file():
        raise ValueError('Missing .codex-plugin/plugin.json at plugin archive root.')
    manifest = json.loads(manifest_path.read_text())
    for key in ('name', 'version', 'description', 'skills', 'mcpServers'):
        if not isinstance(manifest.get(key), str) or not manifest[key]:
            raise ValueError(f'Missing required plugin.json field: {key}')
    interface = manifest.get('interface')
    if not isinstance(interface, dict):
        raise ValueError('plugin.json must include an interface object.')
    for key in ('displayName', 'shortDescription', 'longDescription', 'developerName', 'websiteURL', 'logo', 'composerIcon'):
        if not isinstance(interface.get(key), str) or not interface[key]:
            raise ValueError(f'Missing required interface field: {key}')
    for url_key in ('websiteURL', 'privacyPolicyURL', 'termsOfServiceURL'):
        if url_key in interface:
            if not isinstance(interface[url_key], str) or not interface[url_key].startswith('https://'):
                raise ValueError(f'interface.{url_key} must be an https:// URL.')

    skills_dir = _validate_relative_path(directory, manifest['skills'], 'skills')
    if not (skills_dir / 'creatly-canvas/SKILL.md').is_file():
        raise ValueError('Missing skills/creatly-canvas/SKILL.md.')

    mcp_path = _validate_relative_path(directory, manifest['mcpServers'], 'mcpServers')
    mcp = json.loads(mcp_path.read_text())
    if set(mcp) != {'mcpServers'} or set(mcp['mcpServers']) != {environment_config.MCP_SERVER_NAME}:
        raise ValueError('MCP config must declare exactly the creatly server.')
    server = mcp['mcpServers'][environment_config.MCP_SERVER_NAME]
    valid_urls = {f'https://{domain}{environment_config.MCP_ENDPOINT_PATH}'
                  for _, domain, _, _ in environment_config.ENVIRONMENTS.values()}
    valid_urls.add(f'https://{environment_config.GLOBAL_DOMAIN}{environment_config.MCP_ENDPOINT_PATH}')
    if set(server) != {'type', 'url'} or server['type'] != 'http' or server['url'] not in valid_urls:
        raise ValueError('Invalid remote HTTP MCP server configuration.')

    if 'apps' in manifest:
        app_path = _validate_relative_path(directory, manifest['apps'], 'apps')
        app_data = json.loads(app_path.read_text())
        if 'apps' not in app_data or environment_config.MCP_SERVER_NAME not in app_data['apps']:
            raise ValueError('Invalid .app.json binding.')

    _validate_png_icon(_validate_relative_path(directory, interface['logo'], 'interface.logo'), 'interface.logo')
    _validate_png_icon(_validate_relative_path(directory, interface['composerIcon'], 'interface.composerIcon'), 'interface.composerIcon')

    for path in directory.rglob('*.md'):
        text = re.sub(r'```[\s\S]*?```|`[^`\n]+`', '', path.read_text())
        for dest in re.findall(r'\]\(([^\s)]+)\)', text):
            if dest.startswith(('https://', 'http://', 'mailto:', '#')):
                continue
            target = (path.parent / dest.split('#')[0]).resolve()
            if not target.is_relative_to(directory.resolve()) or not target.is_file():
                raise ValueError(f'Broken or external local reference: {path.name} -> {dest}')

    for forbidden in ('.agents', '.claude-plugin', '.codebuddy-plugin', 'plugins', 'config', 'scripts/test_upload_file.py'):
        if (directory / forbidden).exists():
            raise ValueError(f'Unexpected marketplace or test artifact in submission root: {forbidden}')
    for path in directory.rglob('*'):
        if path.is_symlink() or path.suffix in {'.zip', '.token', '.pyc'} or path.name == '.env':
            raise ValueError(f'Unexpected private or generated file in submission: {path.name}')
    return manifest


def package_codex_submission(root, environment, output, region='cn', openai_app_id=None,
                             privacy_policy_url=None, terms_of_service_url=None):
    root, output = Path(root).resolve(), Path(output).resolve()
    environment = environment_config.normalize_environment(environment)
    branch, domain, _, version = environment_config.resolve_environment(environment, region)
    if root == output or root.is_relative_to(output):
        raise ValueError('Output cannot be the source repository or its parent.')
    if output.is_relative_to(root) and not output.is_relative_to(root / 'dist'):
        raise ValueError('Inside the repository, export only under dist/.')
    slug = 'creatly-canvas-global' if region == 'global' else (
        'creatly-canvas' if branch == 'main' else f'creatly-canvas-{branch}')
    archive = output.parent / f'{slug}-{version}.zip'
    if output.is_symlink() or archive.is_symlink():
        raise ValueError('Output and archive must not be symbolic links.')
    if output.exists() and not output.is_dir():
        raise ValueError('Output must be a directory.')

    with tempfile.TemporaryDirectory(prefix='creatly-codex-submission-') as temp:
        temp = Path(temp)
        marketplace = environment_config.export_package(
            root, environment, 'codex', temp / 'marketplace',
            openai_app_id=openai_app_id, region=region,
        )
        staged = temp / 'plugin'
        shutil.copytree(marketplace / 'plugins/creatly-canvas', staged)

        # Strip development unit test script and its invocation from the submission bundle.
        test_script = staged / 'scripts/test_upload_file.py'
        if test_script.exists():
            test_script.unlink()
        upload_guide = staged / 'scripts/README.md'
        if upload_guide.exists():
            upload_guide.write_text(re.sub(
                r"```bash\npython3 -m unittest discover -s scripts -p 'test_upload_file\.py'\n```\n\n",
                '', upload_guide.read_text()))

        if region == 'global':
            codex_overlay = root / 'connectors/codex'
            if not codex_overlay.is_dir():
                raise ValueError('Missing connectors/codex overlay for global Codex submission.')
            shutil.rmtree(staged / 'skills/creatly-canvas')
            shutil.copytree(codex_overlay / 'skills/creatly-canvas', staged / 'skills/creatly-canvas')
            shutil.copyfile(codex_overlay / 'README.md', staged / 'README.md')
            shutil.copyfile(codex_overlay / 'scripts/README.md', staged / 'scripts/README.md')
            shutil.rmtree(staged / 'docs', ignore_errors=True)

        manifest_path = staged / '.codex-plugin/plugin.json'
        manifest = json.loads(manifest_path.read_text())
        if privacy_policy_url:
            manifest['interface']['privacyPolicyURL'] = privacy_policy_url
        if terms_of_service_url:
            manifest['interface']['termsOfServiceURL'] = terms_of_service_url
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')

        validate_submission(staged)
        expected = snapshot(staged)
        if output.exists() and any(output.iterdir()) and snapshot(output) != expected:
            raise ValueError('Output is not empty and differs; choose a new or empty directory.')

        packed = temp / 'submission.zip'
        with zipfile.ZipFile(packed, 'w', zipfile.ZIP_DEFLATED) as z:
            for relative, data in sorted(expected.items()):
                item = zipfile.ZipInfo(relative, date_time=(2020, 1, 1, 0, 0, 0))
                item.compress_type = zipfile.ZIP_DEFLATED
                item.external_attr = 0o100644 << 16
                z.writestr(item, data)

        if archive.exists() and archive.read_bytes() != packed.read_bytes():
            raise ValueError('Archive already exists and differs; choose another output parent.')
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(staged, output, dirs_exist_ok=True)
        if not archive.exists():
            shutil.copyfile(packed, archive)
    return output, archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('environment', choices=('dev', 'test', 'main', 'production'))
    parser.add_argument('--region', choices=environment_config.REGIONS, default='cn',
                        help='Production site: cn (default) or global (creatly.ai).')
    parser.add_argument('--output', type=Path,
                        help='A new or matching plugin directory; a ZIP is created beside it.')
    parser.add_argument('--openai-app-id', help='Actual registered OpenAI app ID for this environment.')
    parser.add_argument('--privacy-policy-url', help='Public HTTPS privacy policy URL for OpenAI review.')
    parser.add_argument('--terms-of-service-url', help='Public HTTPS terms of service URL for OpenAI review.')
    args = parser.parse_args()
    environment = environment_config.normalize_environment(args.environment)
    try:
        key = environment_config.package_key(environment, args.region)
        output = args.output or ROOT / 'dist' / key / 'codex-submission' / 'creatly-canvas'
        directory, archive = package_codex_submission(
            ROOT, environment, output,
            region=args.region,
            openai_app_id=args.openai_app_id,
            privacy_policy_url=args.privacy_policy_url,
            terms_of_service_url=args.terms_of_service_url,
        )
        print(json.dumps({'directory': str(directory), 'zip': str(archive)}, ensure_ascii=False))
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))
