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
        # কোনো ক্লিপ যেন ৪.৫ সেকেন্ডের বেশি না হয় তা নিশ্চিত করা
        clip_duration = min(duration, 4.5)
        print(f"Applying Pro Anti-Copyright edits to scene {i+1}...")
        
        # Pro Anti-Copyright ফিল্টার:
        # ১. স্পিড ১.০৮x করা (setpts=0.92*PTS)
        # ২. ভিডিও উল্টে দেওয়া (hflip) ও ১০% ক্রপ জুম
        # ৩. পেছনে ব্লার ব্যাকগ্রাউন্ড দিয়ে তার ওপর ফ্রেম বসানো (Frame-in-Frame)
        filter_complex = (
            "[0:v]setpts=0.92*PTS,hflip,scale=1280:720,boxblur=20:5[bg];"
            "[0:v]setpts=0.92*PTS,hflip,crop=iw*0.88:ih*0.88,scale=1160:652,eq=brightness=0.04:contrast=1.08:saturation=1.15[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2[v]"
        )
        
        cmd = [
            "ffmpeg", "-y",
            "-ss", start_time,
            "-t", str(clip_duration + 1),
            "-i", "movie.mp4",
            "-i", audio_file,
            "-filter_complex", filter_complex,
            "-map", "[v]", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k",
            "-t", str(duration),
            clip_file
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        concat_list.append(f"file '{clip_file}'")

    with open("clips.txt", "w") as f:
        f.write("\n".join(concat_list))

    print("Merging all anti-copyright scenes...")
    merge_cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "clips.txt", "-c", "copy", "final_movie_explained.mp4"
    ]
    subprocess.run(merge_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("100% Anti-Copyright Video Ready: final_movie_explained.mp4")

if __name__ == "__main__":
    create_final_video()
