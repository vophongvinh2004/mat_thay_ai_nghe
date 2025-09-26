# Machine Translation App

## Prerequisites

- Python 3.9+
- [FFmpeg](https://ffmpeg.org/download.html) added to your system `PATH` (required by `pydub` to convert from WebM to WAV)
- Internet access to download the pretrained Wav2Vec2 model on first run

## Installation

```powershell
Set-Location -Path f:\7_RINGS\machine_translation
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running the app

```powershell
Set-Location -Path f:\7_RINGS\machine_translation
.\.venv\Scripts\Activate.ps1
python app.py
```

Once the server starts, open `http://127.0.0.1:5000/` in your browser.

## Notes

- The Wav2Vec2 model weights (~1 GB) will be downloaded the first time you run the app. This may take several minutes.
- If audio uploads fail with an error mentioning `ffmpeg`, verify that FFmpeg is installed and available from the command line.
- Media processing can be CPU intensive; close other applications if you experience slow performance.
