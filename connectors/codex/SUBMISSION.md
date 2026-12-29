# Global Creatly submission

Build the English package from the repository root with Python 3.9 or newer.

```bash
python3 scripts/package-codex-submission.py main --region global
python3 -m unittest discover -s scripts
python3 -m unittest discover -s plugins/creatly-canvas/scripts
```

The global directory version, listing overrides, review cases, commerce disclosure and publication settings live in [submission.json](submission.json). The version applies only to this distribution. The builder prints the paths to the folder and ZIP under `dist/main-global/codex-submission/<version>/` and reports missing review links. It refuses to overwrite a different build. Only the ZIP is for the [OpenAI directory](https://developers.openai.com/plugins/deploy/submission).

This submission uses the Codex package format. Keep the listing at `interface` in `.codex-plugin/plugin.json`, review and publication data under `extensions["com.openai"]`, and OAuth settings on the server in `.mcp.json`. In local testing with Codex 0.179.0, a portable MCP manifest with server extensions hid the server from plugin discovery. Keep the single Codex manifest and test the installed version after changes. Private app bindings are stripped from the export.

## Prepare the review

Use an isolated account with a writable project named Harbor Lights on the first page of projects. Add a text node named Opening beat with more than 60 characters and a frame named Lighthouse with a prompt and a valid saved image model. Leave Sound cue absent before the creation test. Run the five positive and three negative prompts in separate conversations and record the observed behavior. Reset the demo fixture between runs. Keep test credentials and access instructions in the secure dashboard fields.

The global package includes the [privacy policy](https://creatly.ai/privacy) and [terms](https://creatly.ai/terms) from `submission.json`. Review both pages and play the video in a signed-out browser. Confirm that the pages cover this plugin and publisher. Use `--privacy-policy-url` and `--terms-of-service-url` to override the defaults if the URLs change. Supply the verified recording URL and use a fresh destination for the final build.

```bash
python3 scripts/package-codex-submission.py main --region global \
  --output dist/main-global/codex-submission/final/creatly-canvas \
  --demo-recording-url "${DEMO_URL:?Set DEMO_URL}" \
  --require-review-materials
```

The flag checks link presence and syntax. Public accessibility, policy coverage, live tool behavior and portal validation require separate checks. The ZIP includes the cases, so revise them in the source and rebuild to change imported cases. An empty country list deliberately enables all available countries.
