# Local Upload Helper (`upload_file.py`)

Helper script for uploading local media files to Creatly via signed HTTPS PUT URLs returned by `upload(action="prepare")`.

## Commands

Inspect a local file before calling `upload(action="prepare")`:

```bash
python3 scripts/upload_file.py inspect /path/to/file.png
```

Upload the file using the `0600` JSON saved from `upload(action="prepare")`:

```bash
python3 scripts/upload_file.py put /path/to/file.png --prepare-json /tmp/creatly-upload.json
```

Delete the temporary `--prepare-json` file after `upload(action="complete")` succeeds.
