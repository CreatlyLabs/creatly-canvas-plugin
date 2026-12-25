# Nodes, Subjects & Media References

## Writing, Grouping & Deleting

- Pass only fields supported by the live `createNode` / `updateNode` schema. Populate `idempotencyKey`, `expectedNodeStates`, `expectedSourceFiles`, or version guards from the latest tool response.
- Set display names with the live label field (e.g. `label`) rather than assuming prompt text becomes the title. Verify `label` and `parentNode` from the write response or a targeted `getNodes` read.
- `type="text"` nodes display `content` directly—never call `generateNodes` just to render static text.
- `parentNode` defines group containment; `parentIds` defines upstream input dependencies (`B.parentIds = [A]` means `A -> B`). `parentIds` replaces the full list, so preserve existing IDs when appending.
- Before calling `deleteNodes`, read `fields=["deletion"]` to inspect impact and pass the required `expectedDeletions` within user-approved scope.

## Default Image Nodes vs. Subject Library

- **Default:** Create characters, scenes, props, and design sheets as standard image nodes (`type="frame"`). Do not call subject lookup, creation, or asset plan tools for ordinary image requests.
- **Explicit Subject Library requests only:** Call `createSubject` only when the user explicitly asks to create a subject or add to the Subject Library. Check existing subjects first to avoid duplicates.
  - Required fields typically include `projectId`, `idempotencyKey`, `kind` (`character` or `scene`), and `label` (plus `sceneDescription` for `scene`). Props/custom categories use `scene` with `subjectType`/`subjectTypeId`.
  - Keep `elementId`, `subjectNodeId`, `generationNodeIds`, and `assetTaskPlans` distinct.
  - Reference subjects using the `mentionToken` from live responses inside `content` (or live schema fields), then read back to confirm server resolution.

## Two Ways to Attach Uploaded Files (`fileRef`)

1. **Node's own media:** Pass `fileRef: { id: "<fileId>" }` to `createNode` (`frame` for image, `video` for video, `audio` for audio) or `updateNode`. Mounting does not trigger paid generation.
2. **Generation input reference:** Add to `generationParams.referenceResources` with matching media type and role:
   - Image: `IMAGE` / `REFERENCE` (or `FIRST_FRAME` / `LAST_FRAME` for keyframes per live schema)
   - Video: `VIDEO` / `SOURCE_VIDEO`
   - Audio: `AUDIO` / `SOURCE_AUDIO`

Verify mounted files with `getNodes(detail="full", fields=["media"])`.
