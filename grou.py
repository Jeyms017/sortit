"""
📂 Download Folder Auto-Organizer
Watches your Downloads folder and automatically sorts files into subfolders.

Install dependency first:
    pip install watchdog

Run:
    python Grou.py
"""

import os
import shutil
import time
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

#  CONFIGURATION  (edit to customize)

DOWNLOADS_FOLDER = Path.home() / "Downloads"

FOLDER_MAP = {
    "Photos":    [".jpg", ".jpeg", ".png", ".gif", ".bmp",
                  ".svg", ".webp", ".tiff", ".heic", ".raw"],
    "Music":     [".mp3", ".wav", ".flac", ".aac", ".ogg",
                  ".wma", ".m4a", ".opus", ".aiff"],
    "Videos":    [".mp4", ".mkv", ".avi", ".mov", ".wmv",
                  ".flv", ".webm", ".m4v", ".mpeg", ".3gp"],
    "Documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx",
                  ".ppt", ".pptx", ".txt", ".csv", ".md", ".epub"],
    "Archives":  [".zip", ".rar", ".7z", ".tar", ".gz",
                  ".bz2", ".iso"],
    "Programs":  [".exe", ".msi", ".apk", ".deb", ".pkg"],
    "Code":      [".py", ".js", ".ts", ".html", ".css",
                  ".json", ".sql", ".sh", ".bat", ".java"],
    "Fonts":     [".ttf", ".otf", ".woff", ".woff2"],
    "Torrents":  [".torrent"],
}

# Extensions to IGNORE (temp/incomplete download files)
IGNORE_EXTS = {".tmp", ".part", ".crdownload", ".download"}

# Seconds to wait before moving (lets downloads finish writing)
MOVE_DELAY = 2.0

#  LOGGING

LOG_FILE = Path(__file__).parent / "organizer.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)

# Build reverse lookup: ".jpg" → "Photos"
EXT_TO_FOLDER = {
    ext.lower(): folder
    for folder, exts in FOLDER_MAP.items()
    for ext in exts
}

#  HELPERS

def get_category(file: Path) -> str:
    """Return category folder name for the file."""
    ext = file.suffix.lower()
    if ext in IGNORE_EXTS:
        return None
    return EXT_TO_FOLDER.get(ext, "Others")


def resolve_conflict(dest: Path) -> Path:
    """Append (2), (3)... if a file with the same name already exists."""
    if not dest.exists():
        return dest
    counter = 2
    while True:
        candidate = dest.parent / f"{dest.stem} ({counter}){dest.suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def move_file(src: Path) -> None:
    """Move a file to its proper category subfolder."""
    if not src.exists() or src.suffix.lower() in IGNORE_EXTS:
        return

    category = get_category(src)
    if category is None:
        return

    dest_folder = DOWNLOADS_FOLDER / category
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest = resolve_conflict(dest_folder / src.name)

    try:
        shutil.move(str(src), str(dest))
        log.info(f"  ✅  {src.name}  →  {category}/")
    except PermissionError:
        log.warning(f"  ⚠️   Skipped (file in use): {src.name}")
    except Exception as e:
        log.error(f"  ❌  Error moving {src.name}: {e}")

# ──────────────────────────────────────────
#  WATCHDOG EVENT HANDLER
# ──────────────────────────────────────────

class DownloadHandler(FileSystemEventHandler):

    def on_created(self, event):
        if event.is_directory:
            return
        file = Path(event.src_path)
        # Only handle files directly inside Downloads (not subfolders)
        if file.parent != DOWNLOADS_FOLDER:
            return
        time.sleep(MOVE_DELAY)   # wait for download to finish
        move_file(file)

    def on_moved(self, event):
        """Catches files renamed/moved into the Downloads folder."""
        if event.is_directory:
            return
        dest = Path(event.dest_path)
        if dest.parent != DOWNLOADS_FOLDER:
            return
        time.sleep(MOVE_DELAY)
        move_file(dest)

# ──────────────────────────────────────────
#  STARTUP: organize existing files
# ──────────────────────────────────────────

def organize_existing():
    log.info("📋  Organizing existing files in Downloads...")
    files = [f for f in DOWNLOADS_FOLDER.iterdir() if f.is_file()]
    if not files:
        log.info("    Folder is already clean!\n")
        return
    for f in files:
        move_file(f)
    log.info(f"    Done — {len(files)} file(s) processed.\n")

# ──────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────

def main():
    print("""
╔══════════════════════════════════════════════╗
║     📂  Download Folder Auto-Organizer       ║
╠══════════════════════════════════════════════╣
║  Watching your Downloads folder...           ║
║  Press Ctrl+C to stop.                       ║
╚══════════════════════════════════════════════╝
""")
    log.info(f"📁  Downloads path : {DOWNLOADS_FOLDER}")
    log.info(f"📝  Log file       : {LOG_FILE}\n")

    organize_existing()

    handler = DownloadHandler()
    observer = Observer()
    observer.schedule(handler, str(DOWNLOADS_FOLDER), recursive=False)
    observer.start()

    log.info("👁️   Watcher started. Drop files into Downloads to test!\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("\n🛑  Stopping...")
        observer.stop()

    observer.join()
    log.info("✅  Organizer stopped.")


if __name__ == "__main__":
    main()
