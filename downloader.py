import gdown
import os
import subprocess

def download_files():
    movie_id = os.environ.get("MOVIE_ID")
    srt_id = os.environ.get("SRT_ID")
    voice_id = os.environ.get("VOICE_ID")
    
    print("Downloading movie...")
    gdown.download(id=movie_id, output="movie.mp4", quiet=False)
    
    print("Downloading subtitle...")
    gdown.download(id=srt_id, output="subtitle.srt", quiet=False)
    
    print("Downloading your voice sample...")
    gdown.download(id=voice_id, output="raw_voice", quiet=False)
    
    print("Cleaning background noise from your voice...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "raw_voice",
        "-af", "highpass=f=100,lowpass=f=8000,afftdn=nf=-25",
        "my_voice.wav"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    print("All files ready!")

if __name__ == "__main__":
    download_files()
