
# DownTube - YouTube Downloader

A modern, responsive YouTube video and audio downloader built with Python, Flask, yt-dlp, HTML, CSS, and JavaScript.

## Features

- Download supported YouTube videos in MP4 format.
- Extract audio into MP3 format.
- Modern dark-themed interface.
- Responsive design.
- Real-time download progress.
- Background processing.
- Simple and lightweight Flask backend.

## Preview

Run the application locally to explore the interface.

## Tech Stack

- Python
- Flask
- yt-dlp
- HTML5
- CSS3
- JavaScript

## Requirements

- Python 3.10 or newer.
- FFmpeg installed and available in PATH.
- Internet connection.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/youtube-downloader.git
```

### 2. Enter the project directory

```bash
cd youtube-downloader
```

### 3. Create a virtual environment

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Install FFmpeg

macOS (Homebrew):

```bash
brew install ffmpeg
```

Ubuntu / Debian:

```bash
sudo apt update
sudo apt install ffmpeg
```

Windows:

Download FFmpeg from:

https://ffmpeg.org/download.html

Make sure FFmpeg is available in your system PATH.

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

Visit:

http://127.0.0.1:5000

## Project Structure

```text
youtube-downloader/
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
└── downloads/
    └── .gitkeep
```

## Usage

1. Open the application.
2. Paste a supported YouTube video URL.
3. Select MP4 or MP3.
4. Click Start Download.
5. Monitor the progress.
6. Save the completed file.

## Legal Disclaimer

This project is provided for educational and personal use.

Only download content that you own or have explicit permission to download, and ensure your use complies with applicable copyright laws and YouTube's Terms of Service.

This project is not affiliated with, endorsed by, or sponsored by YouTube or Google.

The developers are not responsible for misuse of this software.

## License

This project is licensed under the MIT License.

See the LICENSE file for details.
