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

def create_beat_intro(total_movie_dur):
    print("Creating clean Beat-Sync Intro...")
    beat_times = [
        max(150, total_movie_dur * 0.22),
        max(300, total_movie_dur * 0.44),
        max(450, total_movie_dur * 0.66),
        max(600, total_movie_dur * 0.82)
    ]
    intro_parts = []
    for idx, bt in enumerate(beat_times):
        p_path = f"clips/intro_b_{idx}.mp4"
        zoom = "1.10" if idx % 2 == 0 else "1.18"
        vf = (
            f"scale=trunc(iw*{zoom}/2)*2:trunc(ih*{zoom}/2)*2,"
            "scale=1920:1080:force_original_aspect_ratio=increase,"
            "crop=1920:1080,"
            "eq=contrast=1.14:saturation=1.22"
        )
        subprocess.run([
            "ffmpeg", "-y", "-ss", str(bt), "-t", "0.9",
            "-i", "movie.mp4", "-vf", vf, "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", p_path
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(p_path):
            intro_parts.append(f"file 'intro_b_{idx}.mp4'")

    with open("clips/intro_list.txt", "w") as f:
        f.write("\n".join(intro_parts))

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "clips/intro_list.txt", "-c", "copy", "clips/intro_raw.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        "ffmpeg", "-y", "-i", "clips/intro_raw.mp4",
        "-f", "lavfi", "-t", "3.6",
        "-i", "sine=frequency=55:sample_rate=44100,afade=t=in:ss=0:d=0.15,afade=t=out:st=2.8:d=0.8,volume=0.55",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "clips/channel_intro.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def build_video():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("clips", exist_ok=True)
    total_movie_dur = get_duration("movie.mp4")

    create_beat_intro(total_movie_dur)
    concat_list = []
    if os.path.exists("clips/channel_intro.mp4"):
        concat_list.append("file 'channel_intro.mp4'")

    for i, scene in enumerate(scenes):
        audio_path = f"audios/part_{i}.mp3"
        clip_path = f"clips/clip_{i}.mp4"
        base_sec = time_to_sec(scene["start_time"])
        audio_dur = get_duration(audio_path)
        if audio_dur <= 0:
            continue

        print(f"Rendering Clean Synced 1080p clip {i+1}/{len(scenes)}...")

        sub_clips = []
        rem_dur = audio_dur
        sub_idx = 0
        curr_sec = base_sec

        while rem_dur > 0.2:
            chunk = min(4.0, rem_dur)
            sub_filename = f"sub_{i}_{sub_idx}.mp4"
            sub_path = f"clips/{sub_filename}"
            zoom_factor = "1.06" if sub_idx % 2 == 0 else "1.11"

            vf_filter = (
                f"scale=trunc(iw*{zoom_factor}/2)*2:trunc(ih*{zoom_factor}/2)*2,"
                "scale=1920:1080:force_original_aspect_ratio=increase,"
                "crop=1920:1080,"
                "eq=contrast=1.06:saturation=1.12:brightness=0.02"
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
            curr_sec += chunk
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

    print("Merging all clean synced clips...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "clips/concat.txt", "-c", "copy", "temp_merged.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Adding subtle copyright-free background ambience...")
    total_dur = get_duration("temp_merged.mp4")
    if total_dur > 0:
        subprocess.run([
            "ffmpeg", "-y",
            "-i", "temp_merged.mp4",
            "-f", "lavfi", "-t", str(total_dur),
            "-i", "anoisesrc=color=pink:amplitude=0.012,lowpass=f=180,aecho=0.8:0.88:60:0.4",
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

    print("Clean Synced 1080p Video is ready!")

if __name__ == "__main__":
    build_video()
