# Local Media Uploads

Verify that the `upload` tool is available in the live MCP v3 catalog before uploading. Full script usage is in [Upload Script README](../../../scripts/README.md).

## 4-Step Direct Upload Flow

1. **Inspect locally:** Run `python3 scripts/upload_file.py inspect <local-file>` to get `filename`, `contentType`, `sizeBytes`, and `md5` (never send raw local paths or Base64 in MCP arguments).
2. **Prepare upload:** Call `upload(action="prepare", ...)` and save the returned signed URL, headers, and `uploadId` to a `0600` temporary JSON file.
3. **Upload bytes directly:** Run `python3 scripts/upload_file.py put <local-file> --prepare-json <temp.json>` to PUT raw bytes directly to object storage (never send Creatly OAuth tokens to storage).
4. **Complete registration:** Call `upload(action="complete", uploadId=...)` to obtain the real `fileRef`, then delete the temporary JSON file.

Attach the returned `fileRef` as either node media or a generation reference per [Nodes & Subjects](nodes-and-subjects.md), verify with `getNodes(detail="full", fields=["media"])`, and deliver the clickable node link. Uploading does not trigger paid generation.

Supports image, video, audio, and `.txt`/`.md` files. On PUT/complete timeout or `409`, query `complete` with the same `uploadId` before preparing a new upload.
