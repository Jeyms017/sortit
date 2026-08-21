from pathlib import Path
import shutil

Downloads_folder = Path.home() / "Downloads"

OTHERS_FOLDER = "Others"

def CheckDownloadsFolder():
    if not Downloads_folder.exists():
        print("Downloads folder does not exist.")
        return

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


def organize_downloads(): 
    for item in Downloads_folder.iterdir():
        if item.is_file(): 
            ext = item.suffix.lower()
            for folder, extensions in FOLDER_MAP.items(): 
                if ext in extensions:
                    target_folder = Downloads_folder / folder
                    target_folder.mkdir(exist_ok=True)
                    shutil.move(item, target_folder / item.name)
                    print(f"Moved {item.name} to {target_folder}")
                    break
                # Skip files with no matching folder
                if not ext in extensions:
                    print(f"Skipping {item.name}, no matching folder found.")
                    continue
            # No matching folder found       
            else:
                target_folder = Downloads_folder / OTHERS_FOLDER
                target_folder.mkdir(exist_ok=True)
                shutil.move(item, target_folder / item.name)
                print(f"No matching folder for {item.name}, moving to '{OTHERS_FOLDER}'")

if __name__ == "__main__":
    CheckDownloadsFolder()
    organize_downloads()            
