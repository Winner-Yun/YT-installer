import os
import shutil
import sys
import yt_dlp


DOWNLOAD_DIR = "downloads"


def build_ydl_options(mode: str, output_dir: str) -> dict:
    """Build yt-dlp options for 'video' or 'mp3' mode."""
    outtmpl = os.path.join(output_dir, "%(title)s.%(ext)s")

    if mode == "mp3":
        return {
            "format": "bestaudio/best",
            "outtmpl": outtmpl,
            "ignoreerrors": True,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
        }

    # Video + Audio mode
    return {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "outtmpl": outtmpl,
        "ignoreerrors": True,
    }


def select_mode() -> str:
    """Prompt the user to choose between Video+Audio or MP3-only mode."""
    while True:
        print("\n=== Select Download Mode ===")
        print("1. Include Video (MP4)")
        print("2. Only MP3 (Audio)")
        print("(Press Ctrl+C to exit)")

        choice = input("Choose option (1 or 2): ").strip()
        if choice == "1":
            return "video"
        if choice == "2":
            return "mp3"
        print("Invalid choice. Please enter 1 or 2.")


def download_url(url: str, mode: str) -> None:
    """Download a YouTube video, playlist, or channel URL using yt-dlp."""
    target_dir = os.path.join(DOWNLOAD_DIR, mode)
    os.makedirs(target_dir, exist_ok=True)

    if mode == "mp3" and shutil.which("ffmpeg") is None:
        print("Warning: FFmpeg was not found in PATH. MP3 conversion may fail.")

    options = build_ydl_options(mode, target_dir)
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])
        print(f"\nDone! Saved to: {os.path.abspath(target_dir)}")
    except yt_dlp.utils.DownloadError as err:
        print(f"\nDownload failed: {err}")
    except Exception as err:
        print(f"\nUnexpected error: {err}")


def link_input_loop(mode: str) -> None:
    """Loop for pasting YouTube links until user types 'back'."""
    mode_label = "Include Video (MP4)" if mode == "video" else "Only MP3"
    print(f"\n--- Mode: {mode_label} ---")
    print("Paste a YouTube link (video, playlist, or channel).")
    print("Type 'back' to change mode, or press Ctrl+C to exit.")

    while True:
        url = input(f"\n[{mode_label}] Paste YouTube link (or 'back'): ").strip()
        if not url:
            continue
        if url.lower() == "back":
            return
        download_url(url, mode)


def main() -> None:
    print("YouTube Downloader Console")
    try:
        while True:
            mode = select_mode()
            link_input_loop(mode)
    except (KeyboardInterrupt, EOFError):
        print("\n\nStopped by user. Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
