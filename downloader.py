import gdown
import os
import glob
import subprocess

def download_folder():
    folder_url = os.environ.get("DRIVE_FOLDER_URL")
    print("Downloading movie from your Google Drive folder...")
    gdown.download_folder(url=folder_url, output="drive_files", quiet=False, use_cookies=False)

    movies = glob.glob("drive_files/*.mp4") + glob.glob("drive_files/*.mkv")
    os.rename(movies[0], "movie.mp4")

    print("Extracting fast audio for Gemini...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "movie.mp4",
        "-vn", "-ar", "16000", "-ac", "1", "-b:a", "24k",
        "movie_audio.mp3"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Movie ready in seconds!")

if __name__ == "__main__":
    download_folder()
