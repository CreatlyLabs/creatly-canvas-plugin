# Nodes, Subjects & Media References

## Writing, Grouping & Deleting

- Use `createNodes` or `updateNodes` even for one node. Both take `projectId`, a stable `idempotencyKey` for this logical write, and a `nodes` array. Read the outline before placing a new node to avoid duplicates.
- For creation, provide a unique `clientRef` and `type` per item. Match each returned `createdNodes[].id` to its `clientRef`. Verify text card contents by ID with `getNodes` using full detail and the content field.
- For updates, include each `nodeId` and only its requested changes. Supply `expectedNodeStates` keyed by ID using the latest `writeState` from `getNodes`. Never guess digests. Check for concurrent changes before retrying.
- Set display names with the live label field (e.g. `label`) rather than assuming prompt text becomes the title. Verify `label` and `parentNode` from the write response or a targeted `getNodes` read.
- `type="text"` nodes display `content` directly—never call `generateNodes` just to render static text.
- `parentNode` defines group containment; `parentIds` defines upstream input dependencies (`B.parentIds = [A]` means `A -> B`). `parentIds` replaces the full list, so preserve existing IDs when appending.
- Before calling `deleteNodes`, use `getNodes` with full detail and `fields=["deletion"]`. Verify the impact is approved and supply each `nodeId`, `stateDigest` and `affectedNodeIds` in `expectedDeletions`.

## Default Image Nodes vs. Subject Library

- **Default:** Create characters, scenes, props, and design sheets as standard image nodes (`type="frame"`). Do not call subject lookup, creation, or asset plan tools for ordinary image requests.
- **Explicit Subject Library requests only:** Call `upsertSubject(operation="create")` only when the user explicitly asks to create a subject or add to the Subject Library. Check existing subjects via `listSubjects` first. Use `operation="update"` with the returned `elementId` for edits.
  - Required fields typically include `projectId`, `idempotencyKey`, `kind` (`character` or `scene`), and `label` (plus `sceneDescription` for `scene`). Props/custom categories use `scene` with `subjectType`/`subjectTypeId`.
  - In `mentionSubjects`, distinguish library `elementId`, canvas `elementNodeId` and opaque `mentionId`. Either of the first two can be null.
  - Preserve existing `[@mentionId]` references in `content` using each returned `mentionId` verbatim. Use `bindSubjects` with the appropriate live action for explicit binding changes, preserving other bindings. Read back `subjects` to verify the result.

## Two Ways to Attach Uploaded Files (`fileRef`)

1. **Node's own media:** Pass `fileRef: { id: "<fileId>" }` within a `createNodes` item (`frame` for image, `video` for video, `audio` for audio) or an `updateNodes` item. Replacing existing media requires explicit user intent. Mounting does not trigger paid generation.
2. **Generation input reference:** Add to `generationParams.referenceResources` with matching media type and role:
   - Image: `IMAGE` / `REFERENCE` (or `FIRST_FRAME` / `LAST_FRAME` for keyframes per live schema)
   - Video: `VIDEO` / `SOURCE_VIDEO`
   - Audio: `AUDIO` / `SOURCE_AUDIO`

Verify mounted files with `getNodes` using full detail and `fields=["media"]`. For input references check `fields=["generationParams"]` instead.
