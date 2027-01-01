import json
import os
import random
import subprocess
from concurrent.futures import ThreadPoolExecutor

def get_duration(file_path):
    if not os.path.exists(file_path):
        return 0.0
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", file_path]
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

def get_font_path():
    fonts = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
    ]
    for f in fonts:
        if os.path.exists(f):
            return f
    return ""

def create_pre_intro_animation(total_movie_dur):
    print("Creating Pro YouTuber Pre-Intro Flash Animation...")
    flash_times = [max(60, total_movie_dur * 0.18), max(140, total_movie_dur * 0.38), max(220, total_movie_dur * 0.58), max(300, total_movie_dur * 0.78)]
    flash_parts = []
    for idx, ft in enumerate(flash_times):
        p_path = f"clips/pre_flash_{idx}.mp4"
        vf = (
            "hflip,scale=2160:1215:force_original_aspect_ratio=increase,crop=2160:1215,"
            "zoompan=z='min(zoom+0.01,1.15)':d=20:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30,"
            "eq=contrast=1.16:saturation=1.28:brightness=0.02,"
            "drawbox=x=0:y=0:w=iw:h=95:color=black@1:t=fill,drawbox=x=0:y=ih-95:w=iw:h=95:color=black@1:t=fill,"
            "fade=t=in:st=0:d=0.12:color=white,fade=t=out:st=0.53:d=0.12,format=yuv420p"
        )
        subprocess.run(["ffmpeg", "-y", "-ss", str(ft), "-t", "0.65", "-i", "movie.mp4", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-r", "30", p_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(p_path):
            flash_parts.append(f"file 'pre_flash_{idx}.mp4'")
    if not flash_parts:
        return
    with open("clips/pre_intro_list.txt", "w") as f:
        f.write("\n".join(flash_parts))
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips/pre_intro_list.txt", "-c:v", "copy", "clips/pre_intro_raw.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-i", "clips/pre_intro_raw.mp4", "-f", "lavfi", "-t", "2.6", "-i", "sine=frequency=55:sample_rate=44100,afade=t=in:st=0:d=0.08,afade=t=out:st=1.9:d=0.7,volume=0.8", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "clips/pre_intro.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def create_pro_intro(total_movie_dur):
    print("Creating Pro YouTuber Colored Cinematic Animated Intro (1080p)...")
    if os.path.exists("custom_intro.mp4"):
        subprocess.run(["ffmpeg", "-y", "-i", "custom_intro.mp4", "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080", "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "clips/channel_intro.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return
    beat_times = [max(90, total_movie_dur * 0.12), max(180, total_movie_dur * 0.22), max(270, total_movie_dur * 0.32), max(360, total_movie_dur * 0.40)]
    intro_parts = []
    for idx, bt in enumerate(beat_times):
        p_path = f"clips/intro_b_{idx}.mp4"
        zoom = "1.12" if idx % 2 == 0 else "1.18"
        vf = f"hflip,scale=trunc(iw*{zoom}/2)*2:trunc(ih*{zoom}/2)*2,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,colorbalance=rs=-0.03:gs=0.01:bs=0.05,eq=contrast=1.16:saturation=1.25:brightness=-0.22,gblur=sigma=2.5,fade=t=in:st=0:d=0.15,fade=t=out:st=0.75:d=0.15"
        subprocess.run(["ffmpeg", "-y", "-ss", str(bt), "-t", "0.9", "-i", "movie.mp4", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-r", "30", p_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(p_path):
            intro_parts.append(f"file 'intro_b_{idx}.mp4'")
    with open("clips/intro_list.txt", "w") as f:
        f.write("\n".join(intro_parts))
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips/intro_list.txt", "-c:v", "copy", "clips/intro_raw.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    font_path = get_font_path()
    font_opt = f"fontfile={font_path}:" if font_path else ""
    if os.path.exists("logo.png"):
        filter_complex = "[1:v]scale=820:-1,format=rgba,zoompan=z='min(zoom+0.0028,1.25)':d=108:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=820x460:fps=30,fade=t=in:st=0.2:d=0.7:alpha=1,fade=t=out:st=2.8:d=0.7:alpha=1[anim_logo];[0:v][anim_logo]overlay=(W-w)/2:(H-h)/2,vignette=PI/4,fade=t=in:st=0:d=0.4,fade=t=out:st=3.1:d=0.5[v]"
        subprocess.run(["ffmpeg", "-y", "-i", "clips/intro_raw.mp4", "-loop", "1", "-t", "3.6", "-i", "logo.png", "-f", "lavfi", "-t", "3.6", "-i", "sine=frequency=52:sample_rate=44100,afade=t=in:ss=0:d=0.2,afade=t=out:st=2.6:d=1.0,volume=0.55", "-filter_complex", filter_complex, "-map", "[v]", "-map", "2:a:0", "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "clips/channel_intro.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        vf_text = (
            f"drawtext={font_opt}text='SKASH EXPLAINS':fontcolor=#FFD700:fontsize=118:borderw=6:bordercolor=#8B0000:shadowcolor=black@0.9:shadowx=6:shadowy=6:box=1:boxcolor=black@0.55:boxborderw=28:x=(w-text_w)/2:y=(h-text_h)/2-30:alpha='if(lt(t,0.3),0,if(lt(t,0.9),(t-0.3)/0.6,if(lt(t,2.8),1,if(lt(t,3.4),(3.4-t)/0.6,0))))',"
            f"drawtext={font_opt}text='CINEMATIC MOVIE STORYTELLING':fontcolor=#FFFFFF:fontsize=36:borderw=3:bordercolor=#090429:shadowcolor=black@0.85:shadowx=3:shadowy=3:x=(w-text_w)/2:y=(h-text_h)/2+75:alpha='if(lt(t,0.6),0,if(lt(t,1.1),(t-0.6)/0.5,if(lt(t,2.8),1,if(lt(t,3.4),(3.4-t)/0.6,0))))',"
            "vignette=PI/4,fade=t=in:st=0:d=0.4,fade=t=out:st=3.1:d=0.5"
        )
        subprocess.run(["ffmpeg", "-y", "-i", "clips/intro_raw.mp4", "-f", "lavfi", "-t", "3.6", "-i", "sine=frequency=52:sample_rate=44100,afade=t=in:ss=0:d=0.2,afade=t=out:st=2.6:d=1.0,volume=0.55", "-vf", vft if False else vf_text, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "clips/channel_intro.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def render_single_scene(args):
    i, scene, total_movie_dur, total_scenes = args
    audio_path = f"audios/part_{i}.mp3"
    clip_path = f"clips/clip_{i}.mp4"
    base_sec = time_to_sec(scene["start_time"])
    audio_dur = get_duration(audio_path)
    if audio_dur <= 0:
        return None
    print(f"Rendering Smooth 1080p clip {i+1}/{total_scenes}...")
    sub_clips = []
    rem_dur = audio_dur + 0.3
    sub_idx = 0
    curr_sec = base_sec
    while rem_dur > 0.2:
        if curr_sec >= total_movie_dur - 5:
            curr_sec = max(60.0, total_movie_dur * 0.45)
        chunk = min(2.4, rem_dur)
        sub_filename = f"sub_{i}_{sub_idx}.mp4"
        sub_path = f"clips/{sub_filename}"
        zoom_factor = random.choice(["1.14", "1.18", "1.22"])
        fade_out_start = max(0.1, chunk - 0.12)
        vf_filter = (
            "hflip,setpts=0.95*PTS,"
            f"scale=trunc(iw*{zoom_factor}/2)*2:trunc(ih*{zoom_factor}/2)*2,"
            "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
            "colorbalance=rs=0.05:gs=-0.02:bs=-0.05:rm=0.03:bm=-0.03,"
            "eq=contrast=1.12:saturation=1.25:brightness=0.02,unsharp=5:5:0.8:5:5:0.0,vignette=PI/4.5,"
            f"fade=t=in:st=0:d=0.12,fade=t=out:st={fade_out_start}:d=0.12,format=yuv420p"
        )
        subprocess.run(["ffmpeg", "-y", "-ss", str(curr_sec), "-t", str(chunk * 1.06), "-i", "movie.mp4", "-vf", vf_filter, "-an", "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-r", "30", sub_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(sub_path):
            sub_clips.append(f"file '{sub_filename}'")
        rem_dur -= chunk
        curr_sec += chunk + random.uniform(1.4, 2.2)
        sub_idx += 1
    if not sub_clips:
        return None
    sub_list_file = f"clips/sublist_{i}.txt"
    with open(sub_list_file, "w") as f:
        f.write("\n".join(sub_clips))
    merged_video = f"clips/v_{i}.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", sub_list_file, "-c:v", "copy", merged_video], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-i", merged_video, "-i", audio_path, "-f", "lavfi", "-t", str(audio_dur + 0.5), "-i", "anoisesrc=color=pink:amplitude=0.015,lowpass=f=220", "-filter_complex", "[1:a]volume=1.15[voice];[2:a]volume=0.25[bg];[voice][bg]amix=inputs=2:duration=first[aout]", "-map", "0:v:0", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", clip_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return f"file 'clip_{i}.mp4'" if os.path.exists(clip_path) else None

def build_video():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)
    os.makedirs("clips", exist_ok=True)
    total_movie_dur = get_duration("movie.mp4")
    create_pre_intro_animation(total_movie_dur)
    create_pro_intro(total_movie_dur)
    concat_list = []
    if os.path.exists("clips/pre_intro.mp4"):
        concat_list.append("file 'pre_intro.mp4'")
    if os.path.exists("clips/channel_intro.mp4"):
        concat_list.append("file 'channel_intro.mp4'")
    tasks = [(i, scene, total_movie_dur, len(scenes)) for i, scene in enumerate(scenes)]
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(render_single_scene, tasks))
    for res in results:
        if res:
            concat_list.append(res)
    with open("clips/concat.txt", "w") as f:
        f.write("\n".join(concat_list))
    print("Merging all 1080p pro color-graded clips...")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips/concat.txt", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "temp_final.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    font_path = get_font_path()
    font_opt = f"fontfile={font_path}:" if font_path else ""
    if os.path.exists("logo.png"):
        subprocess.run(["ffmpeg", "-y", "-i", "temp_final.mp4", "-i", "logo.png", "-filter_complex", "[1:v]scale=150:-1,format=rgba,colorchannelmixer=aa=0.80[wm];[0:v][wm]overlay=W-w-35:35", "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-c:a", "copy", "final_movie_explained.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        vf_wm = f"drawtext={font_opt}text='Skash Explains':fontcolor=#FFE066@0.75:fontsize=34:borderw=2:bordercolor=#990000@0.8:box=1:boxcolor=black@0.35:boxborderw=8:x=w-tw-35:y=35"
        subprocess.run(["ffmpeg", "-y", "-i", "temp_final.mp4", "-vf", vf_wm, "-c:v", "libx264", "-preset", "superfast", "-crf", "20", "-c:a", "copy", "final_movie_explained.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("100% Copyright-Safe 1080p Pro Movie Explainer Video is ready!")

if __name__ == "__main__":
    build_video()
