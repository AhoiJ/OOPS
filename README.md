# OOPS - Offline On Point Subtitles
This Python tool overlays word-by-word subtitles onto a video using Whisper for transcription and MoviePy for rendering. It supports both full-video processing and a test mode that trims to the first 3 minutes.
## Features

    Transcribes spoken audio using Whisper

    Aligns each word with its timestamp

    Renders subtitles with per-word timing and black background boxes

    CLI support with --test and --full flags

    Default mode processes only the first 3 minutes for fast testing

## Installation

    1. Clone the repo
---
    2. Create a virtual environment:
    python -m venv .venv source .venv/bin/activate  
    # Windows: .venv\Scripts\activate
---
    3. Install dependencies
    pip install -r requirements.txt

## Usage
    python script.py <filename> [--test | --full]

### Examples
    mp4 file located at project root
    Run in test mode (default):
    python main.py <filename>.mp4
---
    Explicit test mode:
    python main.py <filename>.mp4 --test
---
    Full video processing:
    python main.py <filename>.mp4 --full
---
    Show help:
    python script.py --help

## Output
    test_output.mp4: Generated in test mode (first 3 minutes)
---
    <filename>_subtitled.mp4: Generated in full mode (entire video)

## Notes
    Whisper model defaults to "medium"; you can switch to "small" for CPU-only systems.

    Subtitle boxes are padded for readability and anchored near the bottom of the video.

