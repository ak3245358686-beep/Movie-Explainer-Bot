import os
import time
import json
import subprocess
from google import genai

def create_lightweight_preview(input_movie="movie.mp4", output_preview="movie_preview.mp4"):
    """Gemini API-তে দ্রুত আপলোড ও প্রসেসিংয়ের জন্য ১ FPS-এর হালকা প্রিভিউ তৈরি"""
    if not os.path.exists(input_movie):
        raise FileNotFoundError(f"{input_movie} পাওয়া যায়নি!")
        
    print("Creating lightweight 1-FPS preview for AI analysis...")
    cmd = [
        "ffmpeg", "-y", "-i", input_movie,
        "-vf", "fps=1,scale=640:-2",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "32",
        "-c:a", "aac", "-b:a", "48k", "-ac", "1",
        output_preview
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    size_mb = os.path.getsize(output_preview) / (1024 * 1024)
    print(f"Preview created: {output_preview} ({size_mb:.2f} MB)")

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
        print("Waiting for video processing...")
        time.sleep(5)
        uploaded_file = client.files.get(name=uploaded_file.name)

    if uploaded_file.state.name != "ACTIVE":
        raise RuntimeError(f"Video upload failed with state: {uploaded_file.state.name}")

    prompt = f"""
    You are an expert cinematic movie explainer and storyteller.
    Watch this entire movie carefully and write a thrilling, engaging, story-driven movie explanation script in {target_lang}.

    STRICT RULES:
    1. Return ONLY a valid JSON array (list of objects). Do not include markdown formatting (no ```json) or extra text.
    2. Create 25 to 40 chronological scenes covering the full story from beginning to climax/ending.
    3. Each object must have exact keys:
       - "start_time": exact timestamp in "HH:MM:SS" format where this scene occurs in the video.
       - "mood": one of ["thriller", "horror", "action", "emotional", "comedy", "suspense"].
       - "narration": engaging storytelling voiceover script in {target_lang} (2-4 sentences per scene).

    Example Output:
    [
      {{"start_time": "00:01:15", "mood": "suspense", "narration": "গল্পের শুরুতেই আমরা দেখতে পাই এক নির্জন বাড়িতে রহস্যময় কিছু ঘটতে চলেছে..."}},
      {{"start_time": "00:05:40", "mood": "thriller", "narration": "হঠাৎ দরজায় কড়া নাড়ার শব্দ শুনে নায়ক চমকে ওঠে..."}}
    ]
    """

    # এক মডেল বন্ধ হলে বা লিমিট শেষ হলে অটো পরের মডেলে চলে যাবে
    models_to_try = [
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3-flash-preview",
        "gemini-3.1-flash-lite",
        "gemini-4-hydrogen"
    ]

    response = None
    for model_name in models_to_try:
        try:
            print(f"Generating script using {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=[uploaded_file, prompt]
            )
            if response and response.text:
                print(f"Success with {model_name}!")
                break
        except Exception as e:
            print(f"Model {model_name} failed ({e}). Switching to next model...")

    try:
        client.files.delete(name=uploaded_file.name)
    except Exception:
        pass

    if not response or not response.text:
        raise RuntimeError("সবগুলো Gemini মডেল ব্যর্থ হয়েছে! API Key বা কোটা চেক করুন।")

    raw_text = response.text.strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.split("\n", 1)[-1]
    if raw_text.endswith("```"):
        raw_text = raw_text.rsplit("```", 1)[0]
    raw_text = raw_text.strip()

    scenes = json.loads(raw_text)
    if not scenes or len(scenes) == 0:
        raise ValueError("Generated script is empty!")

    with open("script.json", "w", encoding="utf-8") as f:
        json.dump(scenes, f, ensure_ascii=False, indent=2)

    print(f"SUCCESS! Saved {len(scenes)} scenes to script.json")

if __name__ == "__main__":
    generate_movie_script()
