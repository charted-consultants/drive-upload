# drive-upload

A small toolkit for managing DJI drone footage — organise files on your SD card, upload to Google Drive, download back, and check what's there. Built on top of [rclone](https://rclone.org/).

## Scripts

| Script | What it does |
|---|---|
| `organise.py` | Sort DJI files on SD card into `YYYY-MM-DD/` subfolders |
| `upload.py` | Upload a local folder up to Google Drive |
| `download.py` | Download a Google Drive folder down to local |
| `progress.py` | Check size or list files in a Drive folder |

## Requirements

- Python 3.8+
- [rclone](https://rclone.org/install/) configured with a remote named **`charted`** pointing to your Google Drive

### Configure rclone

```bash
rclone config
# Add a new remote → name it "charted" → choose Google Drive → follow auth prompts
```

## Usage

### 1. Organise files by date

Reads DJI filenames (`DJI_20260515123456_...`) and moves them into date subfolders.

```bash
python3 organise.py
# Prompts for source folder (default: /Volumes/SD_Card/DCIM/DJI_001)
# Shows a preview and asks for confirmation before moving anything
```

### 2. Upload to Google Drive

```bash
# Interactive
python3 upload.py

# With arguments
python3 upload.py \
  --source /Volumes/SD_Card/DCIM/DJI_001 \
  --folder-id "https://drive.google.com/drive/folders/YOUR_FOLDER_ID"

# Options
--transfers 8       # parallel transfers (default: 4)
--batch-size 100    # files per batch (default: 50, use 0 to disable batching)
--dry-run           # preview without uploading
```

Paste either a full Drive URL or just the folder ID — both work.

### 3. Download from Google Drive

```bash
# Interactive
python3 download.py

# With arguments
python3 download.py \
  --folder-id "https://drive.google.com/drive/folders/YOUR_FOLDER_ID" \
  --dest ~/Downloads/footage

# Options
--transfers 8   # parallel transfers (default: 4)
--dry-run       # preview without downloading
```

### 4. Check what's in a Drive folder

```bash
# Show total size
python3 progress.py --folder-id YOUR_FOLDER_ID

# List individual files
python3 progress.py --folder-id YOUR_FOLDER_ID --list
```

## Upload notes

- `.LRF` files and hidden files (`.*`) are automatically excluded from uploads
- Large folders are split into batches of 50 files by default to avoid timeouts
- Rclone is configured with 10 retries and 10s retry sleep for reliability on large transfers

## Project structure

```
drive-upload/
├── organise.py     # SD card file organiser
├── upload.py       # Drive uploader
├── download.py     # Drive downloader
├── progress.py     # Drive folder inspector
└── utils.py        # Shared rclone helpers
```
