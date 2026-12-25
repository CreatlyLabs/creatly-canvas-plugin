# Reading & Delivery

Check live `inputSchema` limits on MCP v3 before passing optional fields.

## Brief First, Then Targeted Fields

- **Unknown node IDs:** Call `getCanvasContext(detail="brief", includeSubjects=false)` to get IDs, names, types, statuses, and relationships without pulling full text or generation parameters.
- **Known `nodeId` / `externalKey`:** Call `getNodes` directly without scanning the whole canvas.
- **Pagination:** When `complete=false`, pass `nextCursor` verbatim with the same project, `detail`, `nodeType`, and `includeSubjects`. If canvas version changes, restart from page 1.
- **Reuse responses:** Keep same-version results in working memory instead of echoing raw JSON or re-fetching unchanged nodes.

### Recommended `getNodes` Field Selection

| Goal | Parameters |
| --- | --- |
| Title, status, and media summary | `detail="brief", fields=["summary"]` |
| Edit text or prompt | `detail="full", fields=["content","writeState"]` |
| Check model, resolution, or audio | `detail="full", fields=["generationSettings"]` |
| Inspect/replace reference media | `detail="full", fields=["generationParams","writeState"]` (+ subjects if needed) |
| Verify attached output files | `detail="full", fields=["media"]` |
| Check positions, groups, dependencies | Request layout/details fields from live schema |
| Pre-delete check | `fields=["deletion"]` |

Keep `detail="full"` batches small (up to 5 nodes per call). Read subject details via `getCanvasContext` subjects filters (`subjectId`/`subjectQuery`); never swap `elementId` (subject library ID) with `subjectNodeId` (canvas node ID).

## Delivering Clickable Node Links

Present node results as rendered Markdown links using the exact `nodeUrl` returned by Creatly tools (opening a `nodeUrl` centers, selects, and briefly highlights the node on the canvas):

- **Image node:** `[Character 4-View](https://creatly.ai/...) · Image · Completed`
- **Video node:** `[Shot 03 | Opening](https://creatly.ai/...) · Video · Completed (13s)`
- Use a short bullet list or a `Node | Type | Status` table for multiple nodes, keeping the node name clickable.
- Use the real saved node label (or user-specified shot name) as link text—never generic text like "click here" or raw URLs. Escape Markdown characters (`|`, `[`, `]`) in table display text only.
- Report real states (`Created, pending generation`, `Generating`, `Completed`, `Generated, pending mount`, `Failed`). Omit unavailable metrics instead of guessing.
- Reuse `nodeUrl` already returned by `createNode`, `updateNode`, `getNodes`, or `getGenerationStatus` (`nodeLinks[].nodeUrl`). If missing and not yet read, call `getNodes(detail="brief")` once; if still unavailable, link `[Open Project](projectUrl)` with the node name and ID rather than constructing URLs manually.
