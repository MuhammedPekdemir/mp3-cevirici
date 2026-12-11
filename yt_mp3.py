"""YouTube linkini yapistir -> MP3 olarak indir.
MP3'ler: Indirilenler\\YouTube MP3
"""
import os
import sys

try:
    import yt_dlp
except ImportError:
    sys.exit("yt-dlp kurulu degil. Calistir: python -m pip install -U yt-dlp")

OUT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "YouTube MP3")
os.makedirs(OUT_DIR, exist_ok=True)


def progress(d):
    if d["status"] == "downloading":
        print(f"\r  Indiriliyor... {d.get('_percent_str', '').strip():>7}", end="", flush=True)
    elif d["status"] == "finished":
        print("\r  Indirildi, MP3'e cevriliyor...      ")


def convert(url):
    opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(OUT_DIR, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "windowsfilenames": True,
        "progress_hooks": [progress],
        "postprocessors": [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"},
            {"key": "FFmpegMetadata"},
        ],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        print(f"  Tamam: {info.get('title')}.mp3")


def main():
    print(f"MP3'ler buraya kaydedilir: {OUT_DIR}")
    print("Linki yapistir ve Enter'a bas (cikmak icin bos Enter).\n")
    while True:
        try:
            url = input("Link: ").strip().strip("﻿").strip()
        except EOFError:
            break
        if not url:
            break
        if "youtu" not in url:
            print("  Bu bir YouTube linki degil.\n")
            continue
        try:
            convert(url)
        except Exception as e:  # noqa: BLE001
            print(f"\n  Hata: {e}")
        print()
    os.startfile(OUT_DIR)


if __name__ == "__main__":
    main()
