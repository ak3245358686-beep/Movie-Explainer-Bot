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
    """Avengers: Doomsday স্টাইল ডার্ক এমারেল্ড গ্রীন ও গোল্ডেন এপিক ব্র্যান্ড ইন্ট্রো"""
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
            val = int(13000 * env * brass)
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
    """CapCut Pro স্টাইল হাই-ভোল্টেজ সাসপেন্স ও অ্যাকশন বিজিএম"""
    sr = 44100
    total = int(sr * (duration_sec + 2.0))
    epic_notes = [110.00, 130.81, 146.83, 164.81, 130.81, 98.00]
    note_len = int(sr * 1.3)
    beat_len = int(sr * 0.70)

    with wave.open("clips/epic_bgm.wav", "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(total):
            t = i / sr
            bass_drone = 0.50 * math.sin(2 * math.pi * 55.0 * t) + 0.25 * math.sin(2 * math.pi * 82.41 * t)
            b_pos = (i % beat_len) / sr
            war_drum = 0.85 * math.sin(2 * math.pi * 52.0 * b_pos) * math.exp(-15.0 * b_pos) if b_pos < 0.14 else 0.0
            freq = epic_notes[(i // note_len) % len(epic_notes)]
            n_pos = (i % note_len) / sr
            synth = 0.35 * math.sin(2 * math.pi * freq * t) * math.exp(-1.8 * n_pos)
            val = int(1420 * (bass_drone + war_drum + synth))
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

    # CapCut Pro স্টাইল: প্রতি ২.২ সেকেন্ড পরপর ফাস্ট কাট + ডাইনামিক জুম-ইন মোশন + ফ্ল্যাশ ট্রানজিশন
    target_dur = audio_dur + 0.12
    max_clip_len = 2.2
    sub_clips = []
    remaining = target_dur
    curr_time = base_sec
    sub_idx = 0

    while remaining > 0.1:
        seg_dur = min(max_clip_len, remaining)
        safe_start = max(0.0, min(curr_time, max(0.0, total_movie_dur - seg_dur - 1.0)))
        sub_path = f"clips/sub_{i}_{sub_idx}.mp4"

        speed = random.choice(["0.95", "0.96"])
        # প্রতি ২.২ সেকেন্ডে স্মুথ CapCut জুম-ইন মোশন (1.10x থেকে 1.22x পর্যন্ত) + শুরুতে ২ ফ্রেম ফ্ল্যাশ ট্রানজিশন
        vf_filter = (
            f"setpts={speed}*PTS,hflip,"
            "scale=2200:-2,"
            "zoompan=z='min(zoom+0.0018,1.16)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,"
            "fade=t=in:st=0:d=0.07:color=white,"
            "colorbalance=rs=-0.04:gs=0.03:bs=0.04:rm=0.02:gm=0.02,"
            "eq=contrast=1.16:saturation=1.24:brightness=0.01:unsharp=5:5:0.9:5:5:0.0"
        )

        subprocess.run([
            "ffmpeg", "-y", "-ss", str(safe_start), "-i", "movie.mp4",
            "-t", str(seg_dur), "-an",
            "-vf", vf_filter, "-r", "30", "-pix_fmt", "yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
            sub_path
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        if os.path.exists(sub_path) and get_duration(sub_path) > 0:
            sub_clips.append(f"file 'sub_{i}_{sub_idx}.mp4'")

        remaining -= seg_dur
        curr_time += seg_dur + 1.5
        sub_idx += 1

    if not sub_clips:
        return None

    sub_list_path = f"clips/sublist_{i}.txt"
    with open(sub_list_path, "w") as f:
        f.write("\n".join(sub_clips))

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", sub_list_path,
        "-i", audio_path,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-map", "0:v:0", "-map", "1:a:0", "-shortest", clip_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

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
    with ThreadPoolExecutor(max_workers=4) as executor:
        for res in executor.map(render_single_scene, tasks):
            if res:
                concat_list.append(res)

    with open("clips/concat.txt", "w") as f:
        f.write("\n".join(concat_list))

    print("Merging all CapCut-style 2.2s pro 1080p clips...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips/concat.txt",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "clips/merged_raw.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    merged_dur = get_duration("clips/merged_raw.mp4")
    create_epic_action_bgm(merged_dur)

    print("Mixing Epic Doomsday Background Score...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "clips/merged_raw.mp4", "-i", "clips/epic_bgm.wav",
        "-filter_complex", "[1:a]adelay=3500|3500,volume=0.80[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "final_movie_explained.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"SUCCESS! Final Pro Video Duration: {get_duration('final_movie_explained.mp4'):.2f}s")

if __name__ == "__main__":
    build_video()
