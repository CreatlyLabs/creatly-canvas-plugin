# Creatly Canvas

Connect ChatGPT or Codex to **Creatly** (`https://creatly.ai`) through remote Streamable HTTP MCP v3 (`https://creatly.ai/api/agent/mcp/v3`) with standard OAuth—no local canvas server required.

## What It Does

- Inspect Creatly projects, canvas directories, node details, and subjects.
- Create, update, group, and lay out canvas nodes in a compact 2D footprint.
- Upload a user-selected image, video, audio or text file with the [local upload helper](skills/creatly-canvas/scripts/README.md) on hosts with Python 3.8+ and HTTPS PUT access.
- Estimate credits (`quoteGeneration`), submit authorized image/video generation, poll status, and return clickable Markdown node links.
- Includes structured production guides for multi-shot video prompting (`[STYLE LOCK]` / `[SCENE / CONTINUITY]` / `[SHOTS]` with `HARD CUT`), asset prompting & spatial maps, storyboard script cards, 16:9 character 4-view sheets, and modern Japanese TV anime styling (`CALM / TENSE / PEAK`).

## Authentication

The host handles OAuth sign-in, PKCE, secure credential storage, and automatic token refresh directly with `https://creatly.ai`. No tokens or secrets are bundled in this package.
