# Local upload helper

Run these commands from the packaged `skills/creatly-canvas` directory with Python 3.8 or newer on a host that permits local files and HTTPS PUT. Replace the example paths with the selected file and the private response file.

```bash
python3 scripts/upload_file.py inspect "/path/to/file.png"
```

After `upload(action="prepare")`, save the actual response in a private temporary file with mode `0600`. Never put a signed URL on the command line.

```bash
python3 scripts/upload_file.py put "/path/to/file.png" --prepared "/private/path/prepared.json"
```

Delete the temporary file after the PUT attempt, even on error. Keep the upload ID for [completion and recovery](../references/uploads.md).
