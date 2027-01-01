import os
import time
import json
import subprocess
from google import genai

def create_lightweight_preview(input_movie="movie.mp4", output_preview="movie_preview.mp4"):
    if not os.path.exists(input_movie):
        raise FileNotFoundError(f"{input_movie} পাওয়া যায়নি!")
        
    print("Creating 1-FPS lightweight preview for Gemini analysis...")
    cmd = [
        "ffmpeg", "-y", "-i", input_movie,
        "-vf", "fps=1,scale=640:-2",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "32",
        "-c:a", "aac", "-b:a", "48k", "-ac", "1",
        output_preview
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def generate_movie_script():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY সেট করা নেই!")

    target_lang = os.environ.get("TARGET_LANGUAGE", "Bengali")
    client = genai.Client(api_key=api_key)

    create_lightweight_preview("movie.mp4", "movie_preview.mp4")

    print("Uploading movie preview to Gemini File API...")
    uploaded_file = client.files.upload(file="movie_preview.mp4")

    while uploaded_file.state.name == "PROCESSING":
        print("Waiting for AI video processing...")
        time.sleep(5)
        uploaded_file = client.files.get(name=uploaded_file.name)

    if uploaded_file.state.name != "ACTIVE":
        raise RuntimeError(f"Video upload failed: {uploaded_file.state.name}")

    prompt = f"""
    You are a master cinematic movie storyteller (famous for thrilling superhero, sci-fi, and action movie explanations).
    Watch this entire movie from start to end and write a gripping, high-energy, scene-by-scene explanation script in natural, dramatic {target_lang}.

    STRICT RULES:
    1. Return ONLY a valid JSON array of objects.
    2. Create 75 to 95 chronological scenes covering the entire movie in full detail (so the final video becomes 15 to 20 minutes long).
    3. Each object must have exact keys:
       - "start_time": exact timestamp in "HH:MM:SS" format where the scene occurs.
       - "mood": one of ["epic", "action", "thriller", "suspense", "emotional", "horror"].
       - "narration": gripping, fast-paced storytelling voiceover in {target_lang} (3 to 4 impactful sentences per scene).
    """

    # পূর্ণাঙ্গ মাল্টি-মডেল ব্যাকআপ চেইন (একটি বন্ধ হলে বা কোটা শেষ হলে অটো পরেরটিতে যাবে)
    models_to_try = [
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3-flash-preview",
        "gemini-3.0-flash",
        "gemini-3.1-flash-lite",
        "gemini-4-hydrogen"
    ]

    response = None
    for model_name in models_to_try:
        try:
            print(f"Generating script using {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=[uploaded_file, prompt],
                config={"response_mime_type": "application/json"}
            )
            if response and response.text:
                print(f"SUCCESS! Script generated with {model_name}")
                break
        except Exception as e:
            print(f"Model {model_name} unavailable ({e}). Switching to backup model...")

    try:
        client.files.delete(name=uploaded_file.name)
    except Exception:
        pass

    if not response or not response.text:
        raise RuntimeError("সবগুলো ব্যাকআপ Gemini মডেল ব্যর্থ হয়েছে! API Key বা কোটা চেক করুন।")

    scenes = json.loads(response.text.strip())
    if not scenes:
        raise ValueError("Generated script is empty!")

    with open("script.json", "w", encoding="utf-8") as f:
        json.dump(scenes, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(scenes)} detailed scenes to script.json!")

if __name__ == "__main__":
    generate_movie_script()
