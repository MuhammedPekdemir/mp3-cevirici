"""MP3 Cevirici - YouTube linkini yapistir, MP3 olarak indir.
MP3'ler: Indirilenler\\YouTube MP3
"""
import glob
import os
import queue
import shutil
import threading
import tkinter as tk
from tkinter import ttk

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

OUT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "YouTube MP3")


def ensure_deno_on_path():
    """winget ile kurulan deno yeni PATH'i gormeyen pencerelerde de bulunsun."""
    if shutil.which("deno"):
        return
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages")
    for exe in glob.glob(os.path.join(base, "DenoLand.Deno*", "deno.exe")):
        os.environ["PATH"] = os.path.dirname(exe) + os.pathsep + os.environ["PATH"]
        return


class Quiet:
    def debug(self, msg): pass
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass


class App:
    def __init__(self, root):
        self.root = root
        self.events = queue.Queue()
        self.busy = False

        root.title("MP3 Çevirici")
        root.geometry("520x210")
        root.resizable(False, False)

        frm = ttk.Frame(root, padding=16)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="YouTube linki:").pack(anchor="w")
        row = ttk.Frame(frm)
        row.pack(fill="x", pady=(4, 10))
        self.url = tk.StringVar()
        self.entry = ttk.Entry(row, textvariable=self.url)
        self.entry.pack(side="left", fill="x", expand=True, ipady=3)
        self.entry.bind("<Return>", lambda e: self.start())
        ttk.Button(row, text="Yapıştır", command=self.paste).pack(side="left", padx=(6, 0))

        self.btn = ttk.Button(frm, text="MP3'e Çevir", command=self.start)
        self.btn.pack(fill="x", ipady=4)

        self.bar = ttk.Progressbar(frm, maximum=100)
        self.bar.pack(fill="x", pady=(12, 4))

        bottom = ttk.Frame(frm)
        bottom.pack(fill="x")
        self.status = tk.StringVar(value="Linki yapıştır ve Çevir'e bas.")
        ttk.Label(bottom, textvariable=self.status, width=52).pack(side="left")
        ttk.Button(bottom, text="Klasörü aç", command=self.open_folder).pack(side="right")

        if yt_dlp is None:
            self.status.set("yt-dlp kurulu degil. 'MP3 Cevir.bat' ile ac.")
            self.btn.state(["disabled"])

        self.entry.focus()
        root.after(100, self.poll)

    def paste(self):
        try:
            self.url.set(self.root.clipboard_get().strip())
        except tk.TclError:
            pass

    def open_folder(self):
        os.makedirs(OUT_DIR, exist_ok=True)
        os.startfile(OUT_DIR)

    def start(self):
        url = self.url.get().strip()
        if self.busy or not url:
            return
        if "youtu" not in url:
            self.status.set("Bu bir YouTube linki değil.")
            return
        self.busy = True
        self.btn.state(["disabled"])
        self.bar["value"] = 0
        self.status.set("Başlıyor...")
        threading.Thread(target=self.work, args=(url,), daemon=True).start()

    def work(self, url):
        def hook(d):
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                pct = d.get("downloaded_bytes", 0) * 100 / total if total else 0
                self.events.put(("progress", pct))
            elif d["status"] == "finished":
                self.events.put(("status", "MP3'e çevriliyor..."))

        opts = {
            "format": "bestaudio/best",
            "outtmpl": os.path.join(OUT_DIR, "%(title)s.%(ext)s"),
            "noplaylist": True,
            "quiet": True,
            "noprogress": True,
            "logger": Quiet(),
            "windowsfilenames": True,
            "progress_hooks": [hook],
            "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"},
                {"key": "FFmpegMetadata"},
            ],
        }
        try:
            os.makedirs(OUT_DIR, exist_ok=True)
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
            self.events.put(("done", info.get("title", "")))
        except Exception as e:  # noqa: BLE001
            msg = str(e).replace("ERROR: ", "")
            if "403" in msg:
                msg = "403 hatasi: yt-dlp'yi guncelle (README'ye bak)."
            self.events.put(("error", msg[:120]))

    def poll(self):
        try:
            while True:
                kind, val = self.events.get_nowait()
                if kind == "progress":
                    self.bar["value"] = val
                    self.status.set(f"İndiriliyor... %{val:.0f}")
                elif kind == "status":
                    self.bar["value"] = 100
                    self.status.set(val)
                elif kind in ("done", "error"):
                    self.busy = False
                    self.btn.state(["!disabled"])
                    if kind == "done":
                        self.bar["value"] = 100
                        self.status.set(f"Bitti: {val}")
                        self.url.set("")
                    else:
                        self.bar["value"] = 0
                        self.status.set(f"Hata: {val}")
        except queue.Empty:
            pass
        self.root.after(100, self.poll)


if __name__ == "__main__":
    ensure_deno_on_path()
    root = tk.Tk()
    try:
        ttk.Style().theme_use("vista")
    except tk.TclError:
        pass
    App(root)
    root.mainloop()
