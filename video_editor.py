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

def create_doomsday_epic_intro(channel_name="SKASH EXPLAINS", duration=3.5):
    print("Creating Pro Cinematic Brand Intro...")
    w, h, fps = 1920, 1080, 30
    total_frames = int(duration * fps)
    font_path = get_font_path()
    font = ImageFont.truetype(font_path, 104) if font_path else ImageFont.load_default()
    sub_font = ImageFont.truetype(font_path, 32) if font_path else ImageFont.load_default()

    bg_col = (4, 14, 10, 255)
    ring_col = (35, 225, 115)
    gold_col = (245, 195, 65)
    particle_col = (80, 255, 150, 180)

    sr = 44100
    with wave.open("clips/intro_sfx.wav", "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(int(sr * duration)):
            t = i / sr
            prog = i / (sr * duration)
            if prog < 0.40:
                freq = 50 + (180 * (prog / 0.40))
                env = prog / 0.40
            else:
                dp = (prog - 0.40) / 0.60
                freq = 110 * math.exp(-1.5 * dp) + 42
                env = math.exp(-1.2 * dp)
            brass = math.sin(2 * math.pi * freq * t) + 0.4 * math.sin(2 * math.pi * (freq * 1.5) * t)
            val = int(11000 * env * brass)
            clamped = max(-32767, min(32767, val))
            frames.extend(struct.pack("<hh", clamped, clamped))
        wf.writeframes(frames)

    random.seed(99)
    particles = [[random.randint(0, w), random.randint(0, h), random.uniform(2, 6), random.uniform(2.0, 5.0)] for _ in range(65)]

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
            px = int((p[0] + math.sin(f_idx * 0.1 + p[2]) * 25) % w)
            py = int((p[1] - f_idx * p[3] * 2.5) % h)
            r = int(p[2])
            dfx.ellipse([px - r, py - r, px + r, py + r], fill=particle_col)

        if 0.20 <= prog <= 0.90:
            sp = (prog - 0.20) / 0.70
            rad = int(70 + sp * 900)
            s_alpha = int(230 * (1.0 - sp))
            dfx.ellipse([w // 2 - rad, h // 2 - rad // 2, w // 2 + rad, h // 2 + rad // 2], outline=(*ring_col, s_alpha), width=10)

        canvas = Image.alpha_composite(canvas, fx.filter(ImageFilter.GaussianBlur(radius=14)))
        canvas = Image.alpha_composite(canvas, fx)

        if prog >= 0.28:
            tp = min(1.0, (prog - 0.28) / 0.22)
            alpha = int(255 * tp)
            txt_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            dt = ImageDraw.Draw(txt_layer)

            bbox = dt.textbbox((0, 0), channel_name, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx, ty = (w - tw) // 2, (h - th) // 2 - 20

            dt.text((tx, ty), channel_name, font=font, fill=(*ring_col, alpha // 2))
            canvas = Image.alpha_composite(canvas, txt_layer.filter(ImageFilter.GaussianBlur(radius=16)))
            dt.text((tx, ty), channel_name, font=font, fill=(255, 255, 255, alpha))

            line_w = int((tw + 100) * min(1.0, (prog - 0.32) / 0.28))
            if line_w > 0:
                lx1 = (w - line_w) // 2
                ly = ty + th + 24
                dt.line([(lx1, ly), (lx1 + line_w, ly)], fill=(*gold_col, alpha), width=6)

            if prog > 0.42:
                sub_alpha = min(255, int(255 * ((prog - 0.42) / 0.25)))
                sub_txt = "MULTIVERSE & CINEMATIC STORYTELLING"
                sbbox = dt.textbbox((0, 0), sub_txt, font=sub_font)
                stw = sbbox[2] - sbbox[0]
                dt.text(((w - stw) // 2, ty + th + 45), sub_txt, font=sub_font, fill=(*gold_col, sub_alpha))

            canvas = Image.alpha_composite(canvas, txt_layer)

        proc.stdin.write(np.array(canvas.convert("RGB")).tobytes())

    proc.stdin.close()
    proc.wait()

def create_epic_action_bgm(duration_sec):
    """বিরক্তিকর শব্দ ছাড়া স্মুথ এবং সফট ব্যাকগ্রাউন্ড মিউজিক"""
    sr = 44100
    total = int(sr * (duration_sec + 2.0))
    epic_notes = [110.00, 130.81, 146.83, 164.81, 130.81, 98.00]
    note_len = int(sr * 1.5)

    with wave.open("clips/epic_bgm.wav", "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(total):
            t = i / sr
            pad_drone = 0.25 * math.sin(2 * math.pi * 65.41 * t) + 0.15 * math.sin(2 * math.pi * 98.00 * t)
            freq = epic_notes[(i // note_len) % len(epic_notes)]
            n_pos = (i % note_len) / sr
            melody = 0.30 * math.sin(2 * math.pi * freq * t) * math.exp(-1.5 * n_pos)
            val = int(950 * (pad_drone + melody))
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
        return None

    target_dur = audio_dur + 0.12
    max_clip_len = 1.4
    fade_dur = 0.20
    sub_paths = []
    sub_durs = []
    remaining = target_dur
    curr_time = base_sec
    sub_idx = 0

    while remaining > 0.1:
        seg_dur = min(max_clip_len, remaining)
        actual_cut = seg_dur + (fade_dur if sub_idx > 0 else 0.0)
        safe_start = max(0.0, min(curr_time, max(0.0, total_movie_dur - actual_cut - 1.0)))
        sub_path = f"clips/sub_{i}_{sub_idx}.mp4"

        speed = random.choice(["0.93", "0.94", "1.06"])
        vf_filter = (
            f"format=yuv420p,setpts={speed}*PTS,hflip,"
            "colorbalance=rs=-0.05:gs=0.04:bs=0.05:rm=0.03:gm=-0.02,"
            "eq=contrast=1.18:saturation=1.26:brightness=0.02,"
            "split[main][bg];"
            "[bg]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=25:5[bg_blur];"
            "[main]scale=1728:972:force_original_aspect_ratio=decrease[fg];"
            "[bg_blur][fg]overlay=(W-w)/2:(H-h)/2"
        )

        subprocess.run([
            "ffmpeg", "-y", "-ss", str(safe_start), "-i", "movie.mp4",
            "-t", str(actual_cut), "-an",
            "-vf", vf_filter, "-r", "30", "-pix_fmt", "yuv420p",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
            sub_path
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        dur_created = get_duration(sub_path)
        if os.path.exists(sub_path) and dur_created > 0.3:
            sub_paths.append(sub_path)
            sub_durs.append(dur_created)

        remaining -= seg_dur
        curr_time += seg_dur + 2.2
        sub_idx += 1

    if not sub_paths:
        return None

    if len(sub_paths) == 1:
        subprocess.run([
            "ffmpeg", "-y", "-i", sub_paths[0], "-i", audio_path,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
            "-map", "0:v:0", "-map", "1:a:0", "-shortest", clip_path
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        inputs = []
        for sp in sub_paths:
            inputs.extend(["-i", sp])
        inputs.extend(["-i", audio_path])

        filter_parts = []
        curr_offset = sub_durs[0] - fade_dur
        last_v = "[0:v]"
        for idx in range(1, len(sub_paths)):
            out_v = f"[v{idx}]"
            offset_val = max(0.1, round(curr_offset, 3))
            filter_parts.append(f"{last_v}[{idx}:v]xfade=transition=fade:duration={fade_dur}:offset={offset_val}{out_v}")
            last_v = out_v
            curr_offset += (sub_durs[idx] - fade_dur)

        filter_complex = ";".join(filter_parts)
        audio_input_idx = len(sub_paths)

        cmd = [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", filter_complex,
            "-map", last_v, "-map", f"{audio_input_idx}:a:0",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
            "-shortest", clip_path
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if os.path.exists(clip_path) and get_duration(clip_path) > 0:
        return f"file 'clip_{i}.mp4'"
    return None

def build_video():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("clips", exist_ok=True)
    total_movie_dur = get_duration("movie.mp4")
    print(f"Total Movie Duration: {total_movie_dur:.2f}s | Scenes: {len(scenes)}")

    create_doomsday_epic_intro("SKASH EXPLAINS", duration=3.5)
    concat_list = ["file 'channel_intro.mp4'"]

    tasks = [(i, scene, total_movie_dur, len(scenes)) for i, scene in enumerate(scenes)]
    with ThreadPoolExecutor(max_workers=2) as executor:
        for res in executor.map(render_single_scene, tasks):
            if res:
                concat_list.append(res)

    print(f"Successfully rendered {len(concat_list)-1}/{len(scenes)} scenes!")
    with open("clips/concat.txt", "w") as f:
        f.write("\n".join(concat_list))

    print("Merging all smooth 1.4s blurred-frame 1080p clips...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips/concat.txt",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "clips/merged_raw.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    merged_dur = get_duration("clips/merged_raw.mp4")
    create_epic_action_bgm(merged_dur)

    print("Mixing Clean Voice & Smooth Background Score...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "clips/merged_raw.mp4", "-i", "clips/epic_bgm.wav",
        "-filter_complex",
        "[0:a]aresample=44100,dynaudnorm=f=150:g=15[voice];"
        "[1:a]adelay=3500|3500,volume=0.18[bgm];"
        "[voice][bgm]amix=inputs=2:duration=first:normalize=0[aout]",
        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "final_movie_explained.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"SUCCESS! Final Pro Video Duration: {get_duration('final_movie_explained.mp4'):.2f}s")

if __name__ == "__main__":
    build_video()
