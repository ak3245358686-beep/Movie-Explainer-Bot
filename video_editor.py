import json
import subprocess
import os

def get_audio_duration(audio_path):
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of",
        "default=noprint_wrappers=1:nokey=1", audio_path
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return float(result.stdout)

def create_final_video():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)
        
    os.makedirs("clips", exist_ok=True)
    concat_list = []

    for i, scene in enumerate(scenes):
        audio_file = f"audios/part_{i}.wav"
        clip_file = f"clips/clip_{i}.mp4"
        start_time = scene["start_time"]
        
        if not os.path.exists(audio_file):
            continue
            
        duration = get_audio_duration(audio_file)
        print(f"Cutting and editing scene {i+1} (Duration: {duration:.2f}s)...")
        
        # কপিরাইট এড়াতে: অডিও মিউট (-an), মিরর ইফেক্ট (hflip), হালকা জুম ও ব্রাইটনেস পরিবর্তন
        cmd = [
            "ffmpeg", "-y",
            "-ss", start_time,
            "-t", str(duration),
            "-i", "movie.mp4",
            "-i", audio_file,
            "-vf", "hflip,scale=1344:756,crop=1280:720,eq=brightness=0.03:contrast=1.05",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k",
            "-map", "0:v:0", "-map", "1:a:0",
            "-shortest", clip_file
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        concat_list.append(f"file '{clip_file}'")

    with open("clips.txt", "w") as f:
        f.write("\n".join(concat_list))

    print("Merging all scenes into final video...")
    merge_cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "clips.txt", "-c", "copy", "final_movie_explained.mp4"
    ]
    subprocess.run(merge_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Final video created: final_movie_explained.mp4")

if __name__ == "__main__":
    create_final_video()
