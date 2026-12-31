import json
import os
import subprocess

def get_duration(file_path):
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", file_path
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return float(result.stdout.strip())

def build_video():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("clips", exist_ok=True)
    concat_list = []

    for i, scene in enumerate(scenes):
        audio_path = f"audios/part_{i}.mp3"
        clip_path = f"clips/clip_{i}.mp4"
        start_time = scene["start_time"]
        audio_dur = get_duration(audio_path)

        print(f"Rendering Full HD 1080p clip {i+1}/{len(scenes)}...")

        vf_filter = (
            "scale=1920:1080:force_original_aspect_ratio=increase,"
            "crop=1920:1080,"
            "hflip,"
            "eq=contrast=1.04:saturation=1.08,"
            "drawtext=text='Skash Explains':fontcolor=white@0.85:fontsize=34:"
            "box=1:boxcolor=black@0.45:boxborderw=10:x=w-tw-40:y=35"
        )

        cmd = [
            "ffmpeg", "-y",
            "-ss", start_time,
            "-t", str(audio_dur),
            "-i", "movie.mp4",
            "-i", audio_path,
            "-vf", vf_filter,
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "20",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            clip_path
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(clip_path):
            concat_list.append(f"file '{clip_path}'")

    with open("concat.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(concat_list))

    print("Merging all Full HD clips into final YouTube video...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "concat.txt", "-c", "copy", "final_movie_explained.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Full HD YouTube Video for Skash Explains is ready!")

if __name__ == "__main__":
    build_video()
