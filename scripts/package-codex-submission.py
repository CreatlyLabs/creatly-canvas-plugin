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
import unicodedata
from urllib.parse import urlsplit
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('configure_environment', ROOT / 'scripts/configure-environment.py')
environment_config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(environment_config)

MAX_ICON_BYTES = 5 * 1024 * 1024

GLOBAL_SITE = 'https://' + environment_config.GLOBAL_DOMAIN
GLOBAL_MCP = GLOBAL_SITE + environment_config.MCP_ENDPOINT_PATH
SKILL = Path('skills/creatly-canvas')
GLOBAL_REFERENCES = (
    'anime-look', 'asset-prompts', 'character-four-view', 'generation', 'layout',
    'mcp-execution', 'nodes-and-subjects', 'reading', 'storyboard-cards', 'uploads',
    'video-prompts',
)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def global_server():
    # Verified against the resource and authorization server metadata on creatly.ai.
    auth = {
        'type': 'oauth',
        'authorizationUrl': GLOBAL_SITE + '/oauth2/authorize',
        'tokenUrl': GLOBAL_SITE + '/oauth2/token',
        'registrationUrl': GLOBAL_SITE + '/oauth2/register',
        'client': {'mode': 'dcr'},
        'resource': GLOBAL_MCP,
        'baseScopes': ['mcp:read', 'mcp:write', 'mcp:generate'],
    }
    return {'type': 'http', 'url': GLOBAL_MCP, 'extensions': {'com.openai': {'auth': auth}}}


def stage_global_files(root, staged):
    # Export only reviewed files. Untracked notes and symlinks must not enter the ZIP.
    overlay = root / 'connectors/codex'
    shutil.rmtree(staged / SKILL)
    shutil.rmtree(staged / 'docs')
    for relative in [Path('README.md'), SKILL / 'SKILL.md', SKILL / 'agents/openai.yaml',
                     *(SKILL / f'references/{name}.md' for name in GLOBAL_REFERENCES)]:
        copy_overlay_file(overlay, relative, staged / relative)
    helper = staged / SKILL / 'scripts'
    (staged / 'scripts').rename(helper)
    copy_overlay_file(overlay, Path('scripts/README.md'), helper / 'README.md')


def copy_overlay_file(overlay, relative, target):
    source = overlay / relative
    if source.resolve() != source or not source.is_file():
        raise ValueError(f'Expected a regular public file in connectors/codex: {relative}')
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def _check_https(url, label):
    if not isinstance(url, str) or len(url) > 1024 or re.search(r'[\x00-\x20\\\x7f]', url):
        raise ValueError(f'Invalid {label} URL')
    parsed = urlsplit(url)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username is not None
            or parsed.port == 0 or parsed.netloc.endswith(':')):
        raise ValueError(f'{label} requires a public HTTPS URL without credentials.')


def missing_review_materials(manifest):
    interface = manifest['interface']
    missing = [key for key in ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL')
               if not interface.get(key)]
    review = manifest['extensions']['com.openai']['review']
    if not review.get('demo_recording_url'):
        missing.append('demo_recording_url')
    return missing


def validate_global_metadata(manifest):
    interface = manifest['interface']
    if (manifest['name'] != 'creatly-canvas' or not re.fullmatch(r'\d+\.\d+\.\d+', manifest['version'])
            or manifest['skills'] != './skills/' or manifest['mcpServers'] != './.mcp.json'):
        raise ValueError('Unexpected global plugin identity, version or component path.')
    if interface.get('category') != 'Creativity' or interface['websiteURL'] != GLOBAL_SITE:
        raise ValueError('Expected the global Creatly website and Creativity category.')
    if manifest.get('author', {}).get('name') != interface['developerName']:
        raise ValueError('Author and developer names must match the submitted publisher.')
    for key, limit in [('displayName', 30), ('shortDescription', 30), ('longDescription', 4000),
                       ('developerName', 80)]:
        value = interface[key]
        if not value.strip() or len(value) > limit or (key != 'longDescription' and len(value.splitlines()) != 1):
            raise ValueError(f'Invalid interface.{key} (limit {limit})')
    if 'supportURL' not in interface:
        raise ValueError('Missing interface.supportURL')
    capabilities = interface.get('capabilities')
    if (not isinstance(capabilities, list) or len(capabilities) > 20
            or any(not isinstance(c, str) or not c.strip() or len(c) > 120 for c in capabilities)):
        raise ValueError('Invalid interface.capabilities')
    prompts = interface.get('defaultPrompt', [])
    if (not isinstance(prompts, list) or len(prompts) > 3
            or any(not isinstance(p, str) or not p.strip() or len(p) > 128 or '@' in p
                   or len(p.splitlines()) != 1 for p in prompts)
            or len({' '.join(unicodedata.normalize('NFKC', p).split()) for p in prompts}) != len(prompts)):
        raise ValueError('Invalid or duplicate starter prompts.')
    ext = manifest['extensions']['com.openai']
    review = ext['review']
    if set(review) - {'prompts', 'test_cases', 'commerce', 'commerce_description', 'demo_recording_url'}:
        raise ValueError('Unexpected review fields. Keep reviewer credentials and instructions outside the ZIP.')
    if 'demo_recording_url' in review:
        _check_https(review['demo_recording_url'], 'demo_recording_url')
    if not isinstance(review.get('commerce'), bool) or not review.get('commerce_description', '').strip():
        raise ValueError('Missing commerce declaration.')
    if ext['publication'].get('countries') != []:
        raise ValueError('Global listing must include all available countries.')
    if not ext['publication'].get('release_notes', '').strip():
        raise ValueError('Missing release notes.')
    prompts = review.get('prompts', [])
    if not isinstance(prompts, list) or len(prompts) > 20 or any(
            not isinstance(p, str) or not p.strip() or len(p) > 4000 for p in prompts):
        raise ValueError('Invalid review prompts.')
    for kind, count in [('positive', 5), ('negative', 3)]:
        cases = review['test_cases'][kind]
        if not isinstance(cases, list) or len(cases) != count:
            raise ValueError(f'Expected {count} {kind} review cases.')
        keys = ['description', 'prompt']
        if kind == 'positive':
            keys += ['tools_triggered', 'expected_behavior']
        for case in cases:
            if not isinstance(case, dict) or any(not isinstance(case.get(k), str) or not case[k].strip() for k in keys):
                raise ValueError(f'Incomplete {kind} review case.')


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
    minimum = 256 if label == 'interface.logo' else 48
    if width != height or not minimum <= width <= 4096:
        raise ValueError(f'{label} must be square with sides of {minimum} to 4096 pixels.')


def validate_submission(directory, *, global_package=None):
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
    for url_key in ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL'):
        if url_key in interface:
            _check_https(interface[url_key], 'interface.' + url_key)

    ext = manifest.get('extensions', {}).get('com.openai', {})
    if (any(key in obj for obj in (manifest, ext) for key in ('apps', 'hooks'))
            or (directory / '.app.json').exists()):
        raise ValueError('Public submissions cannot include app bindings or lifecycle hooks.')

    skills_dir = _validate_relative_path(directory, manifest['skills'], 'skills')
    if not (skills_dir / 'creatly-canvas/SKILL.md').is_file():
        raise ValueError('Missing skills/creatly-canvas/SKILL.md.')

    mcp_path = _validate_relative_path(directory, manifest['mcpServers'], 'mcpServers')
    mcp = json.loads(mcp_path.read_text())
    if set(mcp) != {'mcpServers'} or set(mcp['mcpServers']) != {environment_config.MCP_SERVER_NAME}:
        raise ValueError('MCP config must declare exactly the creatly server.')
    server = mcp['mcpServers'][environment_config.MCP_SERVER_NAME]
    if global_package is None:
        global_package = interface['websiteURL'] == GLOBAL_SITE or server.get('url') == GLOBAL_MCP
    if global_package:
        validate_global_metadata(manifest)
        if server != global_server():
            raise ValueError('Expected the global Creatly MCP endpoint and OAuth configuration.')
        # Portable metadata would take precedence, so do not mix formats here.
        if any((directory / name).exists() for name in ('plugin.json', 'mcp.json')):
            raise ValueError('Unexpected portable file in Codex-only archive.')
    else:
        valid_urls = {f'https://{domain}{environment_config.MCP_ENDPOINT_PATH}'
                      for _, domain, _, _ in environment_config.ENVIRONMENTS.values()}
        if set(server) != {'type', 'url'} or server['type'] != 'http' or server['url'] not in valid_urls:
            raise ValueError('Invalid remote HTTP MCP server configuration.')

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
                             privacy_policy_url=None, terms_of_service_url=None, *,
                             demo_recording_url=None, require_review_materials=False):
    if Path(output).is_symlink():
        raise ValueError('Output must not be a symbolic link.')
    root, output = Path(root).resolve(), Path(output).resolve()
    environment = environment_config.normalize_environment(environment)
    branch, _, _, version = environment_config.resolve_environment(environment, region)
    if region == 'global':
        metadata_path = root / 'connectors/codex/submission.json'
        if metadata_path.resolve() != metadata_path:
            raise ValueError('Symlinks are not supported for submission metadata.')
        metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
        version = metadata['version']
        if not re.fullmatch(r'\d+\.\d+\.\d+', version):
            raise ValueError('Expected a numeric release version.')
    elif demo_recording_url or require_review_materials:
        raise ValueError('Review materials are configured for the global submission only.')
    if root == output or root.is_relative_to(output):
        raise ValueError('Output cannot be the source repository or its parent.')
    if output.is_relative_to(root) and not output.is_relative_to(root / 'dist'):
        raise ValueError('Inside the repository, export only under dist/.')
    slug = 'creatly-canvas-global' if region == 'global' else (
        'creatly-canvas' if branch == 'main' else f'creatly-canvas-{branch}')
    archive = output.parent / f'{slug}-{version}.zip'
    if archive.is_symlink():
        raise ValueError('Archive must not be a symbolic link.')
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

        manifest_path = staged / '.codex-plugin/plugin.json'
        manifest = json.loads(manifest_path.read_text())
        # Remove private marketplace bindings only in this temporary public export.
        (staged / '.app.json').unlink(missing_ok=True)
        manifest.pop('apps', None)
        manifest.get('extensions', {}).get('com.openai', {}).pop('apps', None)
        if region == 'global':
            stage_global_files(root, staged)
            manifest['version'] = version
            manifest['interface'].update(metadata['interface'])
            manifest['author']['name'] = manifest['interface']['developerName']
            review = metadata['review']
            if demo_recording_url:
                review['demo_recording_url'] = demo_recording_url
            ext = manifest.setdefault('extensions', {}).setdefault('com.openai', {})
            ext.update(review=review, publication=metadata['publication'])
            write_json(staged / '.mcp.json', {'mcpServers': {'creatly': global_server()}})
        if privacy_policy_url:
            manifest['interface']['privacyPolicyURL'] = privacy_policy_url
        if terms_of_service_url:
            manifest['interface']['termsOfServiceURL'] = terms_of_service_url
        write_json(manifest_path, manifest)
        validate_submission(staged, global_package=region == 'global')
        if require_review_materials and (missing := missing_review_materials(manifest)):
            raise ValueError('Missing review materials: ' + ', '.join(missing))
        expected = snapshot(staged)
        if output.exists() and any(p.is_symlink() for p in output.rglob('*')):
            raise ValueError('Output must not contain symbolic links.')
        if output.exists() and any(output.iterdir()) and snapshot(output) != expected:
            raise ValueError('Output is not empty and differs; choose a new or empty directory.')

        packed = temp / 'submission.zip'
        with zipfile.ZipFile(packed, 'w', zipfile.ZIP_DEFLATED) as z:
            for relative, data in sorted(expected.items()):
                item = zipfile.ZipInfo(relative, date_time=(2020, 1, 1, 0, 0, 0))
                item.compress_type = zipfile.ZIP_DEFLATED
                item.external_attr = 0o100644 << 16
                z.writestr(item, data)

        with zipfile.ZipFile(packed) as check:
            if (check.testzip() or check.namelist() != sorted(expected)
                    or any(check.read(name) != data for name, data in expected.items())):
                raise ValueError('ZIP verification failed.')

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
    parser.add_argument('--openai-app-id', help='Legacy option. Public ZIPs always exclude app bindings.')
    parser.add_argument('--privacy-policy-url', help='Public HTTPS privacy policy URL for OpenAI review.')
    parser.add_argument('--terms-of-service-url', help='Public HTTPS terms of service URL for OpenAI review.')
    parser.add_argument('--demo-recording-url', help='Verified reviewer-accessible HTTPS recording URL.')
    parser.add_argument('--require-review-materials', action='store_true',
                        help='Fail before packaging if required listing or recording URLs are absent.')
    args = parser.parse_args()
    environment = environment_config.normalize_environment(args.environment)
    try:
        key = environment_config.package_key(environment, args.region)
        folder = ROOT / 'dist' / key / 'codex-submission'
        if args.region == 'global':
            folder /= json.loads((ROOT / 'connectors/codex/submission.json').read_text())['version']
        output = args.output or folder / 'creatly-canvas'
        directory, archive = package_codex_submission(
            ROOT, environment, output,
            region=args.region,
            openai_app_id=args.openai_app_id,
            privacy_policy_url=args.privacy_policy_url,
            terms_of_service_url=args.terms_of_service_url,
            demo_recording_url=args.demo_recording_url,
            require_review_materials=args.require_review_materials,
        )
        info = {'directory': str(directory), 'zip': str(archive)}
        if args.region == 'global':
            with zipfile.ZipFile(archive) as package:
                info['missing_review_materials'] = missing_review_materials(
                    json.loads(package.read('.codex-plugin/plugin.json')))
        print(json.dumps(info, ensure_ascii=False))
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))
