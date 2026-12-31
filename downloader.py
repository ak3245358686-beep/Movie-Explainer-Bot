import gdown
import os
import glob
import subprocess

def download_folder():
    folder_url = os.environ.get("DRIVE_FOLDER_URL")
    print("Downloading files from your Google Drive folder...")
    gdown.download_folder(url=folder_url, output="drive_files", quiet=False, use_cookies=False)
    
    movies = glob.glob("drive_files/*.mp4") + glob.glob("drive_files/*.mkv")
    voices = glob.glob("drive_files/*.m4a") + glob.glob("drive_files/*.mp3") + glob.glob("drive_files/*.wav")
    
    os.rename(movies[0], "movie.mp4")
    
    print("Cleaning background noise from your voice...")
    subprocess.run([
        "ffmpeg", "-y", "-i", voices[0],
        "-af", "highpass=f=100,lowpass=f=8000,afftdn=nf=-25",
        "my_voice.wav"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # সাবটাইটেল না থাকলে বট নিজেই মুভির অডিও শুনে subtitle.srt বানিয়ে নেবে
    srts = glob.glob("drive_files/*.srt")
    if srts:
        os.rename(srts[0], "subtitle.srt")
    else:
        print("No subtitle found. Auto-generating subtitle from movie audio...")
        subprocess.run(["whisper", "movie.mp4", "--model", "tiny", "--output_format", "srt", "--output_dir", "."], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.rename("movie.srt", "subtitle.srt")
        
    print("All files ready!")

if __name__ == "__main__":
    download_folder()
