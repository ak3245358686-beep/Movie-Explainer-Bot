import gdown
import os

def download_files():
    movie_id = os.environ.get("MOVIE_ID")
    srt_id = os.environ.get("SRT_ID")
    
    print("Downloading movie...")
    gdown.download(id=movie_id, output="movie.mp4", quiet=False)
    
    print("Downloading subtitle...")
    gdown.download(id=srt_id, output="subtitle.srt", quiet=False)
    print("All files downloaded successfully!")

if __name__ == "__main__":
    download_files()
