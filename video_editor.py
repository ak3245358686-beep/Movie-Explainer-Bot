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

def create_doomsday_epic_intro(channel_name="SKASH EXPLAINS", duration=5.5):
    print("Creating 5.5s Pro Cinematic 3D Energy Brand Intro...")
    w, h, fps = 1920, 1080, 30
    total_frames = int(duration * fps)
    font_path = get_font_path()
    sub_font = ImageFont.truetype(font_path, 34) if font_path else ImageFont.load_default()

    bg_col = (3, 12, 9, 255)
    ring_col = (35, 235, 120)
    gold_col = (255, 200, 60)
    cyan_col = (0, 210, 255)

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
                freq = 45 + (195 * (prog / 0.35))
                env = (prog / 0.35) ** 1.2
                wave_sig = math.sin(2 * math.pi * freq * t) + 0.5 * math.sin(2 * math.pi * (freq * 1.5) * t)
            else:
                dp = (prog - 0.35) / 0.65
                freq = 120 * math.exp(-1.8 * dp) + 40
                env = math.exp(-1.1 * dp)
                shimmer = 0.25 * math.sin(2 * math.pi * 220 * t) * math.exp(-2.0 * dp)
                wave_sig = math.sin(2 * math.pi * freq * t) + 0.45 * math.sin(2 * math.pi * (freq * 2) * t) + shimmer
            val = int(12500 * env * wave_sig)
            clamped = max(-32767, min(32767, val))
            frames.extend(struct.pack("<hh", clamped, clamped))
        wf.writeframes(frames)

    random.seed(99)
    particles = [
        [random.randint(0, w), random.randint(0, h), random.uniform(2, 7), random.uniform(2.5, 6.0), random.choice([ring_col, gold_col, cyan_col])]
        for _ in range(95)
    ]

    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-", "-i", "clips/intro_sfx.wav",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
        "-af", f"afade=t=in:st=0:d=0.05,afade=t=out:st={max(0.5, duration - 0.25)}:d=0.25",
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
            px = int((p[0] + math.sin(f_idx * 0.08 + p[2]) * 35) % w)
            py = int((p[1] - f_idx * p[3] * 2.2) % h)
            r = int(p[2])
            dfx.ellipse([px - r, py - r, px + r, py + r], fill=(*p[4], 190))

        if 0.15 <= prog <= 0.85:
            sp = (prog - 0.15) / 0.70
            rad1 = int(60 + sp * 950)
            alpha1 = int(235 * (1.0 - sp))
            dfx.ellipse([w // 2 - rad1, h // 2 - rad1 // 2, w // 2 + rad1, h // 2 + rad1 // 2], outline=(*ring_col, alpha1), width=12)

            if sp > 0.15:
                sp2 = (sp - 0.15) / 0.85
                rad2 = int(40 + sp2 * 820)
                alpha2 = int(210 * (1.0 - sp2))
                dfx.ellipse([w // 2 - rad2, h // 2 - rad2 // 2, w // 2 + rad2, h // 2 + rad2 // 2], outline=(*gold_col, alpha2), width=7)

        orb_angle = f_idx * 0.12
        ox1 = int(w // 2 + math.cos(orb_angle) * 480)
        oy1 = int(h // 2 + math.sin(orb_angle) * 180)
        ox2 = int(w // 2 + math.cos(orb_angle + math.pi) * 480)
        oy2 = int(h // 2 + math.sin(orb_angle + math.pi) * 180)
        dfx.ellipse([ox1 - 14, oy1 - 14, ox1 + 14, oy1 + 14], fill=(*gold_col, 240))
        dfx.ellipse([ox2 - 14, oy2 - 14, ox2 + 14, oy2 + 14], fill=(*ring_col, 240))

        canvas = Image.alpha_composite(canvas, fx.filter(ImageFilter.GaussianBlur(radius=16)))
        canvas = Image.alpha_composite(canvas, fx)

        if prog >= 0.22:
            tp = min(1.0, (prog - 0.22) / 0.20)
            alpha = int(255 * tp)
            dyn_size = int(88 + (24 * min(1.0, (prog - 0.22) / 0.65)))
            dyn_font = ImageFont.truetype(font_path, dyn_size) if font_path else ImageFont.load_default()

            txt_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            dt = ImageDraw.Draw(txt_layer)

            bbox = dt.textbbox((0, 0), channel_name, font=dyn_font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx, ty = (w - tw) // 2, (h - th) // 2 - 25

            dt.text((tx, ty), channel_name, font=dyn_font, fill=(*ring_col, alpha // 2))
            canvas = Image.alpha_composite(canvas, txt_layer.filter(ImageFilter.GaussianBlur(radius=18)))
            dt.text((tx + 3, ty + 3), channel_name, font=dyn_font, fill=(*gold_col, alpha // 2))
            dt.text((tx, ty), channel_name, font=dyn_font, fill=(255, 255, 255, alpha))

            line_w = int((tw + 140) * min(1.0, (prog - 0.28) / 0.25))
            if line_w > 0:
                lx1 = (w - line_w) // 2
                ly = ty + th + 26
                dt.line([(lx1, ly), (lx1 + line_w, ly)], fill=(*gold_col, alpha), width=6)

            if prog > 0.36:
                sub_alpha = min(255, int(255 * ((prog - 0.36) / 0.22)))
                sub_txt = "MULTIVERSE & CINEMATIC STORYTELLING"
                sbbox = dt.textbbox((0, 0), sub_txt, font=sub_font)
                stw = sbbox[2] - sbbox[0]
                dt.text(((w - stw) // 2, ty + th + 48), sub_txt, font=sub_font, fill=(*gold_col, sub_alpha))

            canvas = Image.alpha_composite(canvas, txt_layer)

        if prog > 0.88:
            fade_alpha = int(255 * ((prog - 0.88) / 0.12))
            fade_overlay = Image.new("RGBA", (w, h), (0, 0, 0, min(255, fade_alpha)))
            canvas = Image.alpha_composite(canvas, fade_overlay)

        proc.stdin.write(np.array(canvas.convert("RGB")).tobytes())

    proc.stdin.close()
    proc.wait()

def create_epic_action_bgm(duration_sec):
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

    target_dur = audio_dur + 0.08
    source_cut = target_dur * 0.82
    safe_start = max(0.0, min(base_sec, max(0.0, total_movie_dur - source_cut - 1.0)))
    temp_v = f"clips/temp_v_{i}.mp4"

    vf_filter = (
        "format=yuv420p,setpts=1.22*PTS,hflip,"
        "colorbalance=rs=-0.05:gs=0.04:bs=0.05:rm=0.03:gm=-0.02,"
        "eq=contrast=1.18:saturation=1.26:brightness=0.02,"
        "split[main][bg];"
        "[bg]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=25:5[bg_blur];"
        "[main]scale=1728:972:force_original_aspect_ratio=decrease[fg];"
        "[bg_blur][fg]overlay=(W-w)/2:(H-h)/2"
    )

    subprocess.run([
        "ffmpeg", "-y", "-ss", str(safe_start), "-i", "movie.mp4",
        "-t", str(source_cut), "-an",
        "-vf", vf_filter, "-r", "30", "-pix_fmt", "yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
        temp_v
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if not os.path.exists(temp_v) or get_duration(temp_v) <= 0.3:
        return None

    af_clean = f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(0.1, round(audio_dur - 0.04, 3))}:d=0.04"

    subprocess.run([
        "ffmpeg", "-y", "-i", temp_v, "-i", audio_path,
        "-af", af_clean,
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

    create_doomsday_epic_intro("SKASH EXPLAINS", duration=5.5)
    concat_list = ["file 'channel_intro.mp4'"]

    tasks = [(i, scene, total_movie_dur, len(scenes)) for i, scene in enumerate(scenes)]
    with ThreadPoolExecutor(max_workers=2) as executor:
        for res in executor.map(render_single_scene, tasks):
            if res:
                concat_list.append(res)

    print(f"Successfully rendered {len(concat_list)-1}/{len(scenes)} scenes!")
    with open("clips/concat.txt", "w") as f:
        f.write("\n".join(concat_list))

    print("Merging all smooth slow-motion 1080p clips...")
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
        "[1:a]adelay=5500|5500,volume=0.18[bgm];"
        "[voice][bgm]amix=inputs=2:duration=first:normalize=0[aout]",
        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "final_movie_explained.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"SUCCESS! Final Pro Video Duration: {get_duration('final_movie_explained.mp4'):.2f}s")

if __name__ == "__main__":
    build_video()
