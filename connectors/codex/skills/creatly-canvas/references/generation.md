# Media Generation & Status

Inspect the target nodes, references, and live model catalog via `listGenerationModels` (use `compact` to locate models, then `full` for the selected `modelIds`) before submitting generation. Live catalog capabilities always override static notes.

## Default Models

Honor explicit user model/parameter choices first, and never overwrite or regenerate existing nodes just because defaults changed.

- **Image (when unspecified):** Creatly Sigma 2.5 Sunburst, 2K (`gpt-image-2.5-sunburst` / `image_gpt25_sunburst`, `resolution: "2k"`). Confirm exact writable fields against the live catalog; omit unsupported `function` or `quality: null`.
- **Video (when unspecified):** Seedance 2.5, 480p, audio enabled (`generationParams.resolution = "480p"`, `generationParams.bgm = true`). Note: `bgm` is the master audio switch (dialogue + ambience + music); do not disable it if the user only wants no background music.
- If a default is unavailable in the live catalog, report the gap instead of silently switching to another paid model or higher tier.

## Submit, Poll & Verify

1. Verify node prompts, parameters, and reference ordering match the user's request.
2. Call `calculateCredits` to get the real quote. Confirm any unapproved spend with the user, then pass the approved cap via `generateNodes.maxCredits`.
3. Record `idempotencyKey`, `generationRef`, and `nodeId` from the submission response. Acceptance is not completion.
4. Poll with `getGenerationStatus`, then confirm the mounted output via `getNodes(detail="full", fields=["media"])`. On timeout or transient error, poll the existing task rather than resubmitting with a new key.
5. Deliver final statuses and clickable node links per [Reading & Delivery](reading.md#delivering-clickable-node-links). Do not claim visual quality passed unless you actually inspected the output media.
