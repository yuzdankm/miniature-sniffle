
import os
import re
import uuid
import threading
from pathlib import Path
from urllib.parse import urlparse

from flask import (
    Flask, render_template, request, jsonify,
    send_from_directory
)
import yt_dlp

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DOWNLOAD_DIR = BASE_DIR / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

jobs = {}
jobs_lock = threading.Lock()

ALLOWED_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
    "www.youtube-nocookie.com"
}


def valid_youtube_url(url):
    try:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()

        return (
            parsed.scheme in ("http", "https")
            and (
                host in ALLOWED_DOMAINS
                or host.endswith(".youtube.com")
            )
        )
    except Exception:
        return False


def update_job(job_id, **kwargs):
    with jobs_lock:
        if job_id in jobs:
            jobs[job_id].update(kwargs)


def download_video(job_id, url, format_type):
    job_folder = DOWNLOAD_DIR / job_id
    job_folder.mkdir(exist_ok=True)

    output_template = str(job_folder / "%(title).150s.%(ext)s")

    def progress_hook(data):
        if data["status"] == "downloading":
            total = data.get("total_bytes") or data.get(
                "total_bytes_estimate"
            )
            downloaded = data.get("downloaded_bytes", 0)

            percent = (
                round(downloaded / total * 100, 1)
                if total else 0
            )

            update_job(
                job_id,
                status="downloading",
                progress=percent,
                speed=data.get("_speed_str", ""),
                eta=data.get("_eta_str", "")
            )

        elif data["status"] == "finished":
            update_job(
                job_id,
                status="processing",
                progress=100
            )

    try:
        options = {
            "outtmpl": output_template,
            "noplaylist": True,
            "progress_hooks": [progress_hook],
            "quiet": True,
            "no_warnings": True,
            "restrictfilenames": True,
        }

        if format_type == "mp3":
            options.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            })
        else:
            options.update({
                "format": "best[ext=mp4]/best",
                "merge_output_format": "mp4",
            })

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title", "Downloaded video")

        files = [
            file for file in job_folder.iterdir()
            if file.is_file() and not file.name.endswith(".part")
        ]

        if not files:
            raise RuntimeError("Downloaded file was not found.")

        final_file = max(files, key=lambda file: file.stat().st_mtime)

        update_job(
            job_id,
            status="completed",
            progress=100,
            title=title,
            filename=final_file.name
        )

    except Exception as error:
        update_job(
            job_id,
            status="error",
            error=str(error)
        )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/download", methods=["POST"])
def start_download():
    data = request.get_json(silent=True) or {}

    url = data.get("url", "").strip()
    format_type = data.get("format", "mp4").lower()

    if not valid_youtube_url(url):
        return jsonify({
            "error": "Please enter a valid YouTube URL."
        }), 400

    if format_type not in ("mp4", "mp3"):
        return jsonify({
            "error": "Unsupported format."
        }), 400

    job_id = uuid.uuid4().hex

    with jobs_lock:
        jobs[job_id] = {
            "status": "starting",
            "progress": 0,
            "title": "",
            "filename": "",
            "error": "",
            "speed": "",
            "eta": ""
        }

    thread = threading.Thread(
        target=download_video,
        args=(job_id, url, format_type),
        daemon=True
    )
    thread.start()

    return jsonify({"job_id": job_id})


@app.route("/api/status/<job_id>")
def download_status(job_id):
    with jobs_lock:
        job = jobs.get(job_id)

        if not job:
            return jsonify({"error": "Job not found."}), 404

        return jsonify(job.copy())


@app.route("/api/file/<job_id>")
def get_file(job_id):
    with jobs_lock:
        job = jobs.get(job_id)

        if not job or job["status"] != "completed":
            return jsonify({"error": "File not ready."}), 404

        filename = job["filename"]

    return send_from_directory(
        DOWNLOAD_DIR / job_id,
        filename,
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )
