
import os
import json
import subprocess

INPUT_FILE = "candidates.json"
OUTPUT_DIR = "output"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def edit_video(video_url, index):
    output_file = f"{OUTPUT_DIR}/meme_{index}.mp4"

    command = [
        "yt-dlp",
        "--no-playlist",
        "-f", "best",
        "--download-sections", "*0-30",
        "--force-keyframes-at-cuts",
        "-o", output_file,
        video_url
    ]

    try:
        subprocess.run(command, check=True, timeout=300)
        print(f"Downloaded: {output_file}")

    except Exception as error:
        print(f"Failed: {error}")


def main():
    if not os.path.exists(INPUT_FILE):
        print("candidates.json not found")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        videos = json.load(file)

    for index, video in enumerate(videos[:5], start=1):
        url = video.get("video_url")

        if url:
            edit_video(url, index)


if __name__ == "__main__":
    main()
    
