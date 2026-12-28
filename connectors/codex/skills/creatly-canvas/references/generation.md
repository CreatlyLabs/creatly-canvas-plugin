# Media Generation & Status

## Choose settings from the live catalog

Use `getNodes` with full detail and `generationSettings` for a saved image or video. Read `generationParams` when references matter. Use `listGenerationModels` with the appropriate `category` and `detail="compact"` to discover available models. Inspect the selected `modelIds` with `detail="full"` before changing settings.

Honor the user's explicit choice and preserve compatible saved settings. For new nodes, prefer a supported 2K image or 480p video with audio where available, subject to the user's instructions and budget. Use only parameters and durations confirmed by the live model. If a requested model is unavailable, report the limitation and ask before switching. Never regenerate to apply a new default.

## Quote before spending

1. Match the requested nodes, prompts and references to the saved settings. Call `quoteGeneration` with `projectId` and `nodeIdList` containing only the selected image, video or audio IDs.
2. Report `requiredCredits`, `creditsEnough` and any blockers. Stop for estimate-only requests, insufficient credits or a non-executable plan. Never initiate a purchase or direct the user to checkout.
3. Confirm any unapproved scope or cost. Only then call `generateNodes` with `projectId`, `nodeIds`, a stable `idempotencyKey` and the approved integer `maxCredits`. Requote changes before submitting. Acceptance means the request was received, not that the media is ready.

## Check the result

Keep the original key, returned `generationRef` and `nodeIds`. When the user asks for status or the next step needs the result, call `getGenerationStatus(generationRef=...)`. Check completed output using `getNodes` with full detail and `fields=["media"]`. If a submission times out without a reference, inspect the existing nodes and report any uncertainty. Do not submit again automatically.

For a failed job, report the reason and the returned project link. Follow `retryPolicy` and leave a new attempt to the user. Follow [Reading & Delivery](reading.md#delivering-clickable-node-links) for links and statuses. Only describe visual quality after actually inspecting the output.
