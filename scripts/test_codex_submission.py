import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('codex_submission', ROOT / 'scripts/package-codex-submission.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CodexSubmissionTest(unittest.TestCase):
    def copy_source(self, destination):
        for directory in ['plugins', '.agents', '.claude-plugin', '.codebuddy-plugin', 'config', 'connectors/codex']:
            shutil.copytree(ROOT / directory, destination / directory,
                            ignore=shutil.ignore_patterns('node_modules', '__pycache__', '*.pyc'))
        shutil.copy(ROOT / 'README.md', destination / 'README.md')
        return destination

    def test_global_codex_submission_has_root_manifest_icons_v3_mcp_and_clean_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)
            source = self.copy_source(parent / 'source')
            output, archive = module.package_codex_submission(
                source, 'main', parent / 'out/creatly-canvas',
                region='global',
                privacy_policy_url='https://creatly.ai/privacy',
                terms_of_service_url='https://creatly.ai/terms',
            )
            manifest = module.validate_submission(output)
            self.assertEqual(manifest['name'], 'creatly-canvas')
            self.assertEqual(manifest['interface']['displayName'], 'Creatly')
            self.assertEqual(manifest['interface']['websiteURL'], 'https://creatly.ai')
            self.assertEqual(manifest['interface']['privacyPolicyURL'], 'https://creatly.ai/privacy')
            self.assertEqual(manifest['interface']['termsOfServiceURL'], 'https://creatly.ai/terms')
            self.assertEqual(manifest['interface']['logo'], './assets/logo.png')
            self.assertEqual(manifest['interface']['composerIcon'], './assets/composer-icon.png')
            self.assertTrue(manifest['interface']['shortDescription'].isascii())
            mcp = json.loads((output / '.mcp.json').read_text())
            self.assertEqual(mcp, {'mcpServers': {'creatly': {'type': 'http', 'url': 'https://creatly.ai/api/agent/mcp/v3'}}})
            with zipfile.ZipFile(archive) as z:
                self.assertIsNone(z.testzip())
                names = set(z.namelist())
                self.assertTrue({'.codex-plugin/plugin.json', '.mcp.json', 'assets/logo.png',
                                 'assets/composer-icon.png', 'skills/creatly-canvas/SKILL.md',
                                 'skills/creatly-canvas/references/video-prompts.md',
                                 'skills/creatly-canvas/references/asset-prompts.md',
                                 'skills/creatly-canvas/references/storyboard-cards.md',
                                 'skills/creatly-canvas/references/anime-look.md'} <= names)
                self.assertFalse(any(name.startswith(('plugins/', '.agents/', '.claude-plugin/')) for name in names))
                self.assertNotIn('scripts/test_upload_file.py', names)
                self.assertNotIn('skills/creatly-canvas/references/canvas-preview.md', names)
                self.assertFalse(any(name.startswith('docs/') for name in names))
                skill_text = z.read('skills/creatly-canvas/SKILL.md').decode()
                self.assertIn('https://creatly.ai/api/agent/mcp/v3', skill_text)
                video_prompt_text = z.read('skills/creatly-canvas/references/video-prompts.md').decode()
                self.assertIn('[STYLE LOCK]', video_prompt_text)
                self.assertIn('HARD CUT', video_prompt_text)
                anime_text = z.read('skills/creatly-canvas/references/anime-look.md').decode()
                self.assertIn('CALM', anime_text)
                self.assertIn('PEAK', anime_text)
                for name in names:
                    if name.endswith(('.md', '.json', '.yaml')):
                        text = z.read(name).decode()
                        for forbidden in ('/api/agent/mcp/v2', 'WorkBuddy', 'creatly.cn', '云谷', '面具之下', '西奥', '陈默', '元气'):
                            self.assertNotIn(forbidden, text, f'{forbidden} leaked in {name}')
                self.assertEqual({name: z.read(name) for name in names}, module.snapshot(output))
            # Idempotent re-run succeeds without changing bytes.
            first_bytes = archive.read_bytes()
            module.package_codex_submission(
                source, 'main', output,
                region='global',
                privacy_policy_url='https://creatly.ai/privacy',
                terms_of_service_url='https://creatly.ai/terms',
            )
            self.assertEqual(archive.read_bytes(), first_bytes)

    def test_cli_builds_submission_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'creatly-canvas'
            result = subprocess.run([
                sys.executable, str(ROOT / 'scripts/package-codex-submission.py'),
                'main', '--region', 'global', '--output', str(output),
            ], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(Path(payload['directory']), output.resolve())
            self.assertTrue(Path(payload['zip']).is_file())
            self.assertEqual(module.validate_submission(output)['interface']['displayName'], 'Creatly')


if __name__ == '__main__':
    unittest.main()
