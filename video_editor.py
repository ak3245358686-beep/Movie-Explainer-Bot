import json
import os
import wave
import math
import struct
import random
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ThreadPoolExecutor

def get_duration(file_path):
    if not os.path.exists(file_path):
        return 0.0
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", file_path]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    val = result.stdout.strip()
    return float(val) if val else 0.0

def time_to_sec(t_str):
    try:
        parts = [float(p) for p in str(t_str).split(":")]
        if len(parts) == 3:
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        elif len(parts) == 2:
            return parts[0] * 60 + parts[1]
        return parts[0]
    except Exception:
        return 0.0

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

def create_samsung_boot_intro(channel_name="SKASH EXPLAINS", duration=3.5, mood="thriller"):
    """সব ধরনের মুভির (Horror/Comedy/Action/Thriller) জন্য পার্মানেন্ট ব্র্যান্ড ইন্ট্রো"""
    print(f"Creating Universal Cinematic Brand Intro ({mood.upper()})...")
    w, h, fps = 1920, 1080, 30
    total_frames = int(duration * fps)
    font_path = get_font_path()
    font = ImageFont.truetype(font_path, 102) if font_path else ImageFont.load_default()
    sub_font = ImageFont.truetype(font_path, 30) if font_path else ImageFont.load_default()

    if "horror" in mood:
        bg_col, ring_col, particle_col = (8, 3, 6, 255), (235, 30, 45), (255, 85, 30, 100)
    elif "comedy" in mood:
        bg_col, ring_col, particle_col = (6, 10, 22, 255), (255, 185, 30), (100, 210, 255, 190)
    else:
        bg_col, ring_col, particle_col = (4, 8, 18, 255), (45, 165, 255), (140, 220, 255, 190)

    sr = 44100
    with wave.open("clips/intro_sfx.wav", "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(int(sr * duration)):
            t = i / sr
            prog = i / (sr * duration)
            if prog < 0.35:
                freq = 45 + (140 * (prog / 0.35))
                env = prog / 0.35
            else:
                drop_p = (prog - 0.35) / 0.65
                freq = 95 * math.exp(-1.8 * drop_p) + 38
                env = math.exp(-1.5 * drop_p)
            sub_bass = math.sin(2 * math.pi * freq * t)
            shimmer = 0.22 * math.sin(2 * math.pi * 440.0 * t) * math.exp(-3.0 * abs(prog - 0.38))
            val = int(12500 * env * (sub_bass + shimmer))
            clamped = max(-32767, min(32767, val))
            frames.extend(struct.pack("<hh", clamped, clamped))
        wf.writeframes(frames)

    random.seed(42)
    particles = [[random.randint(0, w), random.randint(0, h), random.uniform(2, 6), random.uniform(1.5, 4.5)] for _ in range(55)]

    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-", "-i", "clips/intro_sfx.wav",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-shortest", "clips/channel_intro.mp4"
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for f_idx in range(total_frames):
        prog = f_idx / total_frames
        canvas = Image.new("RGBA", (w, h), bg_col)
        fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dfx = ImageDraw.Draw(fx)

        for p in particles:
            px = int((p[0] + math.sin(f_idx * 0.08 + p[2]) * 20) % w)
            py = int((p[1] - f_idx * p[3] * 2.2) % h)
            r = int(p[2])
            dfx.ellipse([px - r, py - r, px + r, py + r], fill=particle_col)

        if 0.25 <= prog <= 0.85:
            sp = (prog - 0.25) / 0.60
            rad = int(80 + sp * 850)
            s_alpha = int(220 * (1.0 - sp))
            dfx.ellipse([w // 2 - rad, h // 2 - rad // 2, w // 2 + rad, h // 2 + rad // 2], outline=(*ring_col, s_alpha), width=8)

        canvas = Image.alpha_composite(canvas, fx.filter(ImageFilter.GaussianBlur(radius=14)))
        canvas = Image.alpha_composite(canvas, fx)
        if prog >= 0.30:
            tp = min(1.0, (prog - 0.30) / 0.25)
            alpha = int(255 * tp)
            txt_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            dt = ImageDraw.Draw(txt_layer)

            bbox = dt.textbbox((0, 0), channel_name, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx, ty = (w - tw) // 2, (h - th) // 2 - 20

            dt.text((tx, ty), channel_name, font=font, fill=(*ring_col, alpha // 2))
            canvas = Image.alpha_composite(canvas, txt_layer.filter(ImageFilter.GaussianBlur(radius=14)))
            dt.text((tx, ty), channel_name, font=font, fill=(255, 252, 248, alpha))

            line_w = int((tw + 80) * min(1.0, (prog - 0.35) / 0.30))
            if line_w > 0:
                lx1 = (w - line_w) // 2
                ly = ty + th + 22
                dt.line([(lx1, ly), (lx1 + line_w, ly)], fill=(*ring_col, alpha), width=5)

            if prog > 0.45:
                sub_alpha = min(255, int(255 * ((prog - 0.45) / 0.25)))
                sub_txt = "CINEMATIC MOVIE STORYTELLING"
                sbbox = dt.textbbox((0, 0), sub_txt, font=sub_font)
                stw = sbbox[2] - sbbox[0]
                dt.text(((w - stw) // 2, ty + th + 42), sub_txt, font=sub_font, fill=(220, 230, 245, sub_alpha))

            canvas = Image.alpha_composite(canvas, txt_layer)

        proc.stdin.write(np.array(canvas.convert("RGB")).tobytes())

    proc.stdin.close()
    proc.wait()

def create_horror_bgm(duration_sec):
    """পুরো ভিডিওর জন্য গা ছমছম করা ডার্ক হরর ড্রোন ও হান্টেড মিউজিক"""
    sr = 44100
    total = int(sr * (duration_sec + 2.0))
    creepy_notes = [130.81, 138.59, 196.00, 207.65, 123.47, 0.0]
    note_len = int(sr * 1.6)
    beat_len = int(sr * 1.15)

    with wave.open("clips/horror_bgm.wav", "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(total):
            t = i / sr
            drone = 0.45 * math.sin(2 * math.pi * 55.0 * t) + 0.30 * math.sin(2 * math.pi * 58.27 * t)
            b_pos = (i % beat_len) / sr
            hb = 0.75 * math.sin(2 * math.pi * 45.0 * b_pos) * math.exp(-18.0 * b_pos) if b_pos < 0.12 else 0.0
            freq = creepy_notes[(i // note_len) % len(creepy_notes)]
            n_pos = (i % note_len) / sr
            piano = 0.35 * math.sin(2 * math.pi * freq * t) * math.exp(-2.2 * n_pos) if freq > 0 else 0.0
            wind = 0.05 * random.uniform(-1.0, 1.0)
            val = int(1450 * (drone + hb + piano + wind))
            clamped = max(-32767, min(32767, val))
            frames.extend(struct.pack("<hh", clamped, clamped))
        wf.writeframes(frames)

def render_single_scene(args):
    i, scene, total_movie_dur, total_scenes = args
    audio_path = f"audios/part_{i}.mp3"
    clip_path = f"clips/clip_{i}.mp4"
    base_sec = time_to_sec(scene.get("start_time", "00:00:00"))
    audio_dur = get_duration(audio_path)

    if audio_dur <= 0:
        print(f"Warning: Audio missing or empty for scene {i+1} ({audio_path})")
        return None

    print(f"Rendering Synced 1080p Clip {i+1}/{total_scenes} (Start: {base_sec}s, Dur: {audio_dur:.2f}s)...")
    target_dur = audio_dur + 0.15
    start_sec = max(0.0, min(base_sec, max(0.0, total_movie_dur - target_dur - 1.0)))
    zoom = random.choice(["1.08", "1.12", "1.15"])

    vf_filter = (
        f"hflip,scale=trunc(iw*{zoom}/2)*2:trunc(ih*{zoom}/2)*2,"
        "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        "colorbalance=rs=-0.06:gs=-0.02:bs=0.05:rm=0.02:bm=0.04,"
        "eq=contrast=1.14:saturation=1.20:brightness=0.01:unsharp=5:5:0.8:5:5:0.0"
    )

    cmd = [
        "ffmpeg", "-y", "-ss", str(start_sec), "-i", "movie.mp4",
        "-i", audio_path, "-t", str(target_dur),
        "-vf", vf_filter, "-r", "30", "-pix_fmt", "yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-map", "0:v:0", "-map", "1:a:0",
        "-shortest", clip_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if os.path.exists(clip_path) and get_duration(clip_path) > 0:
        return f"file 'clip_{i}.mp4'"
    else:
        print(f"Error rendering scene {i+1}: {res.stderr[-300:]}")
        return None

def build_video():
    if not os.path.exists("script.json"):
        raise FileNotFoundError("script.json not found!")

    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("clips", exist_ok=True)
    total_movie_dur = get_duration("movie.mp4")
    print(f"Total Source Movie Duration: {total_movie_dur:.2f} seconds")

    if total_movie_dur <= 0:
        raise RuntimeError("movie.mp4 is missing or corrupted!")

    mood = scenes[0].get("mood", "thriller").lower() if scenes else "thriller"
    create_samsung_boot_intro("SKASH EXPLAINS", duration=3.5, mood=mood)
    concat_list = ["file 'channel_intro.mp4'"]

    tasks = [(i, scene, total_movie_dur, len(scenes)) for i, scene in enumerate(scenes)]
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(render_single_scene, tasks))
        for res in results:
            if res:
                concat_list.append(res)

    print(f"Total clips ready to merge: {len(concat_list)} (including intro)")

    with open("clips/concat.txt", "w") as f:
        f.write("\n".join(concat_list))

    print("Merging all synced clips...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips/concat.txt",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "clips/merged_raw.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    merged_dur = get_duration("clips/merged_raw.mp4")
    print(f"Merged Video Duration: {merged_dur:.2f} seconds")
    create_horror_bgm(merged_dur)

    print("Mixing Horror Background Music...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "clips/merged_raw.mp4", "-i", "clips/horror_bgm.wav",
        "-filter_complex", "[1:a]adelay=3500|3500,volume=0.85[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "final_movie_explained.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    final_dur = get_duration("final_movie_explained.mp4")
    print(f"SUCCESS! Final Video Duration: {final_dur:.2f} seconds")

if __name__ == "__main__":
    build_video()
