import os
import time
import subprocess
from google import genai

def generate_movie_script():
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    print("Creating lightweight visual+audio preview for exact frame sync...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "movie.mp4",
        "-vf", "scale=360:-2,fps=1",
        "-c:v", "libx264", "-crf", "35", "-preset", "ultrafast",
        "-c:a", "aac", "-b:a", "24k", "-ac", "1",
        "movie_preview.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Uploading movie preview to Gemini...")
    video_file = client.files.upload(file="movie_preview.mp4")

    while video_file.state.name == "PROCESSING":
        time.sleep(5)
        video_file = client.files.get(name=video_file.name)

    if selected_lang == "English":
        intro_line = "Hey guys, welcome back to Skash Explains. Today, I am going to tell you the complete story of an incredible movie, scene by scene, just like we are watching it together. So sit back, relax, and let's get straight into the story."
        lang_instruction = "তুমি 'Skash Explains' চ্যানেলের একজন বাস্তব মানুষ এবং দক্ষ গল্পকার। কোনো রোবট বা খবরের পাঠকের মতো না বলে, বন্ধুর সাথে আড্ডা দেওয়ার মতো সহজ, প্রাকৃতিক ও আবেগপূর্ণ ইংরেজিতে গল্পটি বলবে। বাক্যের মাঝে স্বাভাবিক বিরতি (কমা ও দাঁড়ি) ব্যবহার করবে।"
    elif selected_lang == "Hindi":
        intro_line = "हेलो दोस्तों, स्वागत है आपका स्काश एक्सप्लेन्स में। आज मैं आपको एक बेहद शानदार फिल्म की पूरी कहानी, बिल्कुल आसान और दिलचस्प अंदाज में सुनाने वाला हूं। तो चलिए, बिना किसी देरी के कहानी शुरू करते हैं।"
        lang_instruction = "তুমি 'Skash Explains' চ্যানেলের একজন বাস্তব মানুষ এবং দক্ষ গল্পকার। কোনো রোবটের মতো না বলে, বন্ধুর সাথে গল্প করার মতো সহজ, প্রাকৃতিক ও আবেগপূর্ণ হিন্দিতে (देवनागरी) গল্পটি বলবে। বাক্যের মাঝে স্বাভাবিক বিরতি ব্যবহার করবে।"
    else:
        intro_line = "হ্যালো বন্ধুরা, কেমন আছেন সবাই? স্বাগতম আপনাদের প্রিয় চ্যানেল স্ক্যাশ এক্সপ্লেইনসে। আজ আমি আপনাদের দারুণ একটি মুভির পুরো গল্প, একদম সহজ ভাষায়, দৃশ্যের পর দৃশ্য বুঝিয়ে বলব। তো চলুন, আর দেরি না করে মূল গল্পে চলে যাওয়া যাক।"
        lang_instruction = "তুমি 'Skash Explains' চ্যানেলের একজন বাস্তব মানুষ এবং দক্ষ গল্পকার। কোনো রোবট বা সংবাদ পাঠকের মতো কঠিন ভাষায় না বলে, দর্শকের সাথে সামনাসামনি বসে গল্প করার মতো সহজ, প্রাকৃতিক, আবেগপূর্ণ এবং সাবলীল বাংলায় গল্পটি বলবে। কথা বলার মাঝে স্বাভাবিক বিরতি রাখার জন্য কমা (,) ও দাঁড়ি (।) ব্যবহার করবে।"

    prompt = f"""
    {lang_instruction}
    এই পুরো মুভির ভিডিওটি দেখে এবং শুনে এমনভাবে স্ক্রিপ্ট তৈরি করো যেন পর্দায় যে দৃশ্যটি চলছে, দর্শক ঠিক সেই দৃশ্যের কথাই মানুষের কণ্ঠে শুনতে পায়।

    গুরুত্বপূর্ণ নিয়মাবলি:
    ১. আউটপুট শুধুমাত্র একটি JSON লিস্ট ফরম্যাটে দিবে। অন্য কোনো লেখা দিবে না।
    ২. মুভির একদম শুরুর টাইটেল বা ক্রেডিট স্ক্রিন এবং একদম শেষের ক্রেডিট স্ক্রিন সম্পূর্ণ বাদ দিবে।
    ৩. প্রথম দৃশ্যের (Scene 1) 'narration' হবে হুবহু: "{intro_line}" এবং এর 'start_time' হবে মুভির মূল গল্প শুরু হওয়ার একদম প্রথম দৃশ্যের সময়।
    ৪. পুরো মুভির শুরু থেকে শেষ পর্যন্ত কভার করার জন্য মোট ৯৫ থেকে ১১০টি দৃশ্য (Scenes) তৈরি করবে। প্রতিটি 'start_time' ("HH:MM:SS") অবশ্যই ওই দৃশ্যটি শুরু হওয়ার একদম নিখুঁত সেকেন্ড হতে হবে, যাতে কথার আগে বা পরে দৃশ্য না চলে যায়।
    ৫. প্রতিটি 'narration' পড়তে ৮ থেকে ১০ সেকেন্ড সময় লাগবে এবং ভাষা হবে একদম প্রাকৃতিক মানুষের মতো।
    """

    # একটি মডেল ব্যস্ত বা বন্ধ থাকলে সাথে সাথে অন্যটি চালু হবে
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3.5-flash"]
    response = None

    for attempt in range(6):
        current_model = models_to_try[attempt % len(models_to_try)]
        try:
            print(f"Generating human-like {selected_lang} script using {current_model} (Attempt {attempt+1})...")
            response = client.models.generate_content(
                model=current_model,
                contents=[video_file, prompt]
            )
            break
        except Exception as e:
            print(f"Model busy/unavailable ({e}), switching model in 10 seconds...")
            time.sleep(10)

    if response is None:
        raise RuntimeError("Both Gemini models are temporarily overloaded. Please try again in 2 minutes.")

    raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    with open("script.json", "w", encoding="utf-8") as f:
        f.write(raw_text)
    print("Human-like frame-synced script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
