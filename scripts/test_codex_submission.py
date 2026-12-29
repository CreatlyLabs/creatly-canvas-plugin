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
                privacy_policy_url='https://example.org/privacy',
                terms_of_service_url='https://example.org/terms',
            )
            manifest = module.validate_submission(output)
            self.assertEqual(manifest['name'], 'creatly-canvas')
            self.assertEqual(manifest['interface']['displayName'], 'Creatly')
            self.assertEqual(manifest['interface']['websiteURL'], 'https://creatly.ai')
            self.assertEqual(manifest['interface']['privacyPolicyURL'], 'https://example.org/privacy')
            self.assertEqual(manifest['interface']['termsOfServiceURL'], 'https://example.org/terms')
            self.assertEqual(manifest['interface']['logo'], './assets/logo.png')
            self.assertEqual(manifest['interface']['composerIcon'], './assets/composer-icon.png')
            self.assertTrue(manifest['interface']['shortDescription'].isascii())
            mcp = json.loads((output / '.mcp.json').read_text())
            server = mcp['mcpServers']['creatly']
            self.assertEqual(server['type'], 'http')
            self.assertEqual(server['url'], 'https://creatly.ai/api/agent/mcp/v3')
            auth = server['extensions']['com.openai']['auth']
            self.assertEqual(auth['type'], 'oauth')
            self.assertEqual(auth['client'], {'mode': 'dcr'})
            self.assertEqual(auth['registrationUrl'], 'https://creatly.ai/oauth2/register')
            self.assertEqual(auth['authorizationUrl'], 'https://creatly.ai/oauth2/authorize')
            self.assertEqual(auth['tokenUrl'], 'https://creatly.ai/oauth2/token')
            self.assertEqual(auth['resource'], server['url'])
            self.assertEqual(auth['baseScopes'], ['mcp:read', 'mcp:write', 'mcp:generate'])
            self.assertEqual(manifest['author']['name'], 'AXIOM PATH HOLDINGS PTE. LTD.')
            self.assertEqual(manifest['interface']['category'], 'Creativity')
            self.assertLessEqual(len(manifest['interface']['shortDescription']), 30)
            self.assertTrue(manifest['interface']['supportURL'].startswith('https://'))
            meta = manifest['extensions']['com.openai']
            self.assertEqual(meta['publication']['countries'], [])
            self.assertIn(manifest['version'], meta['publication']['release_notes'])
            self.assertIs(meta['review']['commerce'], False)
            cases = meta['review']['test_cases']
            self.assertEqual(len(cases['positive']), 5)
            self.assertEqual(len(cases['negative']), 3)
            self.assertIn('quoteGeneration', cases['positive'][-1]['tools_triggered'])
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
                self.assertFalse(any(name.endswith('test_upload_file.py') for name in names))
                self.assertFalse(names & {'plugin.json', 'mcp.json', '.app.json'})
                self.assertIn('skills/creatly-canvas/scripts/upload_file.py', names)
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
                        self.assertNotRegex(text, r'\b(getCanvasContext|createNode|updateNode|createSubject|calculateCredits|mentionToken|subjectNodeId)\b|--prepare-json')
                self.assertEqual({name: z.read(name) for name in names}, module.snapshot(output))
            # Idempotent re-run succeeds without changing bytes.
            first_bytes = archive.read_bytes()
            module.package_codex_submission(
                source, 'main', output,
                region='global',
                privacy_policy_url='https://example.org/privacy',
                terms_of_service_url='https://example.org/terms',
            )
            self.assertEqual(archive.read_bytes(), first_bytes)

    def test_public_export_ignores_private_bindings_and_unreviewed_files(self):
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)
            source = self.copy_source(parent / 'source')
            config = source / 'config/openai-apps.json'
            original = '{"production-global":"asdk_app_private"}'
            config.write_text(original)
            skill = source / 'connectors/codex/skills/creatly-canvas'
            (skill / 'references/private.md').write_text('Not public')
            (skill / 'credentials.json').write_text('{}')
            output, archive = module.package_codex_submission(
                source, 'main', parent / 'out/creatly-canvas', region='global')
            self.assertEqual(config.read_text(), original)
            with zipfile.ZipFile(archive) as z:
                self.assertNotIn('.app.json', z.namelist())
                self.assertNotIn('apps', json.loads(z.read('.codex-plugin/plugin.json')))
                self.assertFalse(any(n.endswith(('private.md', 'credentials.json')) for n in z.namelist()))
            entry = skill / 'references/reading.md'
            entry.unlink()
            entry.symlink_to(skill / 'references/private.md')
            with self.assertRaisesRegex(ValueError, 'regular public file'):
                module.package_codex_submission(source, 'main', output, region='global')

    def test_review_gate_and_published_link_overrides(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'creatly-canvas'
            with self.assertRaisesRegex(ValueError, 'Missing review materials'):
                module.package_codex_submission(ROOT, 'main', output, region='global',
                                                require_review_materials=True)
            self.assertFalse(output.exists())
            with self.assertRaisesRegex(ValueError, 'without credentials'):
                module.package_codex_submission(ROOT, 'main', output, region='global',
                                                privacy_policy_url='https://user@example.org/privacy')
            _, archive = module.package_codex_submission(
                ROOT, 'main', output, region='global', require_review_materials=True,
                privacy_policy_url='https://example.org/privacy',
                terms_of_service_url='https://example.org/terms',
                demo_recording_url='https://example.org/demo')
            with zipfile.ZipFile(archive) as z:
                manifest = json.loads(z.read('.codex-plugin/plugin.json'))
                self.assertEqual(module.missing_review_materials(manifest), [])
                self.assertEqual(manifest['extensions']['com.openai']['review']['demo_recording_url'],
                                 'https://example.org/demo')

    def test_rejects_regressions_before_upload(self):
        with tempfile.TemporaryDirectory() as temp:
            output, _ = module.package_codex_submission(
                ROOT, 'main', Path(temp) / 'creatly-canvas', region='global')
            manifest = output / '.codex-plugin/plugin.json'
            original = manifest.read_text()
            for key, value in [('category', 'Creative Tools'), ('shortDescription', 'a' * 31),
                               ('defaultPrompt', ['Try this', 'Try  this'])]:
                with self.subTest(key=key):
                    data = json.loads(original)
                    data['interface'][key] = value
                    manifest.write_text(json.dumps(data))
                    with self.assertRaises(ValueError):
                        module.validate_submission(output)
            data = json.loads(original)
            data['extensions']['com.openai']['review']['test_cases']['negative'].pop()
            manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, '3 negative'):
                module.validate_submission(output)
            manifest.write_text(original)
            mcp = output / '.mcp.json'
            servers = json.loads(mcp.read_text())
            del servers['mcpServers']['creatly']['extensions']
            mcp.write_text(json.dumps(servers))
            with self.assertRaisesRegex(ValueError, 'OAuth'):
                module.validate_submission(output)

    def test_packaged_upload_examples_use_the_real_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            output, _ = module.package_codex_submission(
                ROOT, 'main', Path(temp) / 'creatly-canvas', region='global')
            skill = output / 'skills/creatly-canvas'
            helper = skill / 'scripts/upload_file.py'
            for guide in ['references/uploads.md', 'scripts/README.md']:
                self.assertIn('--prepared ', (skill / guide).read_text())
            image = output / 'assets/logo.png'
            result = subprocess.run([sys.executable, str(helper), 'inspect', str(image)],
                                    check=True, capture_output=True, text=True)
            self.assertEqual(json.loads(result.stdout)['sizeBytes'], image.stat().st_size)
            # Stop before the network. An invalid prepare result should reach the helper's validation.
            invalid = Path(temp) / 'invalid.json'
            invalid.write_text('{}')
            result = subprocess.run([sys.executable, str(helper), 'put', str(image), '--prepared', str(invalid)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn('Expected the upload(action=prepare)', result.stderr)

    def test_cli_builds_submission_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'creatly-canvas'
            result = subprocess.run([
                sys.executable, str(ROOT / 'scripts/package-codex-submission.py'),
                'main', '--region', 'global', '--output', str(output),
            ], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload['missing_review_materials'], ['demo_recording_url'])
            self.assertEqual(Path(payload['directory']), output.resolve())
            self.assertTrue(Path(payload['zip']).is_file())
            with zipfile.ZipFile(payload['zip']) as archive:
                interface = json.loads(archive.read('.codex-plugin/plugin.json'))['interface']
                self.assertEqual(interface['privacyPolicyURL'], 'https://creatly.ai/privacy')
                self.assertEqual(interface['termsOfServiceURL'], 'https://creatly.ai/terms')
            self.assertEqual(module.validate_submission(output)['interface']['displayName'], 'Creatly')


if __name__ == '__main__':
    unittest.main()
