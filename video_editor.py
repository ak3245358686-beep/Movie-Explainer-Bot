import json
import os
import subprocess

def get_duration(file_path):
    if not os.path.exists(file_path):
        return 0.0
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", file_path
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    val = result.stdout.strip()
    return float(val) if val else 0.0

def time_to_sec(t_str):
    parts = [float(p) for p in t_str.split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    elif len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]

def build_video():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("clips", exist_ok=True)
    concat_list = []

    for i, scene in enumerate(scenes):
        audio_path = f"audios/part_{i}.mp3"
        clip_path = f"clips/clip_{i}.mp4"
        base_sec = time_to_sec(scene["start_time"])
        audio_dur = get_duration(audio_path)
        if audio_dur <= 0:
            continue

        print(f"Rendering CapCut-Style Premium 1080p clip {i+1}/{len(scenes)}...")

        sub_clips = []
        rem_dur = audio_dur
        sub_idx = 0
        curr_sec = base_sec

        while rem_dur > 0.2:
            chunk = min(3.5, rem_dur)
            sub_filename = f"sub_{i}_{sub_idx}.mp4"
            sub_path = f"clips/{sub_filename}"
            zoom_factor = "1.08" if sub_idx % 2 == 0 else "1.14"

            vf_filter = (
                f"scale=trunc(iw*{zoom_factor}/2)*2:trunc(ih*{zoom_factor}/2)*2,"
                "scale=1920:1080:force_original_aspect_ratio=increase,"
                "crop=1920:1080,"
                "hflip,"
                "eq=contrast=1.06:saturation=1.12:brightness=0.02,"
                "drawtext=text='Skash Explains':fontcolor=white@0.85:fontsize=34:"
                "box=1:boxcolor=black@0.45:boxborderw=10:x=w-tw-40:y=35"
            )

            subprocess.run([
                "ffmpeg", "-y",
                "-ss", str(curr_sec),
                "-t", str(chunk),
                "-i", "movie.mp4",
                "-vf", vf_filter,
                "-an",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "20",
                sub_path
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            if os.path.exists(sub_path):
                sub_clips.append(f"file '{sub_filename}'")

            rem_dur -= chunk
            curr_sec += chunk + 1.5
            sub_idx += 1

        if not sub_clips:
            continue

        sub_list_file = f"clips/sublist_{i}.txt"
        with open(sub_list_file, "w") as sf:
            sf.write("\n".join(sub_clips))

        merged_video = f"clips/v_{i}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", sub_list_file, "-c", "copy", merged_video
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        subprocess.run([
            "ffmpeg", "-y",
            "-i", merged_video,
            "-i", audio_path,
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            clip_path
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        if os.path.exists(clip_path):
            concat_list.append(f"file 'clip_{i}.mp4'")

    with open("clips/concat.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(concat_list))

    print("Merging all clips...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "clips/concat.txt", "-c", "copy", "temp_merged.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Adding subtle copyright-free cinematic background ambience...")
    total_dur = get_duration("temp_merged.mp4")
    if total_dur > 0:
        subprocess.run([
            "ffmpeg", "-y",
            "-i", "temp_merged.mp4",
            "-f", "lavfi", "-t", str(total_dur),
            "-i", "anoisesrc=color=pink:amplitude=0.015,lowpass=f=180,aecho=0.8:0.88:60:0.4",
            "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "final_movie_explained.mp4"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        os.rename("temp_merged.mp4", "final_movie_explained.mp4")

    print("CapCut-Style Premium 1080p Video for Skash Explains is ready!")

if __name__ == "__main__":
    build_video()
