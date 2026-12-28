# Reading & Delivery

Check live `inputSchema` limits on MCP v3 before passing optional fields.

## Find the project and read only what you need

Use `listProjects(page=1, pageSize=...)` for project discovery. Use the returned `projectId` and `projectUrl`. Ask which project to use if names are ambiguous.

- **Unknown node IDs:** Call `getCanvasOutline(projectId=...)` to get IDs, names, types, statuses, and relationships without pulling full text or generation parameters.
- **Known node:** Call `getNodes` with `projectId` and either `nodeIds` or `externalKeys` without scanning the whole canvas.
- **Pagination:** When `complete=false`, pass `nextCursor` verbatim with the same project and `nodeType` filter. If canvas version changes, restart from page 1.
- **Reuse responses:** Keep same-version results in working memory instead of echoing raw JSON or re-fetching unchanged nodes.

### Recommended `getNodes` Field Selection

| Goal | Parameters |
| --- | --- |
| Title, status, and media summary | `detail="brief", fields=["summary"]` |
| Edit text or prompt | `detail="full", fields=["content","writeState"]` |
| Check model, resolution, or audio | `detail="full", fields=["generationSettings"]` |
| Inspect/replace reference media | `detail="full", fields=["generationParams","writeState"]` (+ subjects if needed) |
| Verify attached output files | `detail="full", fields=["media"]` |
| Check positions, groups, dependencies | `detail="full", fields=["details","writeState"]` for relationships and change guards. Use write results for positions if available. |
| Pre-delete check | `detail="full", fields=["deletion"]` |

Read up to 20 nodes in brief mode or 5 in full mode. For library queries use `listSubjects(mode="project", projectId=...)` or `mode="resolve"` with a query. Keep library `elementId` and canvas node IDs distinct.

## Delivering Clickable Node Links

Use only HTTPS links to creatly.ai returned by Creatly. Opening a `nodeUrl` selects the node on the canvas. Escape user-controlled labels before rendering Markdown links.

- Use a short bullet list or a `Node | Type | Status` table for multiple nodes, keeping the node name clickable.
- Use the real saved node label (or user-specified shot name) as link text—never generic text like "click here" or raw URLs. In tables also escape vertical bars.
- Report real states (`Created, pending generation`, `Generating`, `Completed`, `Generated, pending mount`, `Failed`). Omit unavailable metrics instead of guessing.
- Reuse `nodeUrl` already returned by `createNodes`, `updateNodes`, `getNodes`, or `getGenerationStatus` (`nodeLinks[].nodeUrl`). If missing and not yet read, call `getNodes(detail="brief")` once; if still unavailable, link `[Open Project](projectUrl)` with the node name and ID rather than constructing URLs manually.
