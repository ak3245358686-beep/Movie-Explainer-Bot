import os
import time
from google import genai

def generate_movie_script():
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    print(f"Selected Language: {selected_lang}")
    print("Uploading movie audio to Gemini...")
    audio_file = client.files.upload(file="movie_audio.mp3")

    while audio_file.state.name == "PROCESSING":
        time.sleep(3)
        audio_file = client.files.get(name=audio_file.name)

    if selected_lang == "English":
        lang_instruction = "তুমি একজন জনপ্রিয় ইংরেজি (English) মুভি এক্সপ্লেইনার ইউটিউবার। পুরো মুভির গল্পটি আকর্ষণীয় ও সহজ ইংরেজি (English) ভাষায় সাজিয়ে লেখো। প্রতিটি 'narration' অবশ্যই ইংরেজিতে হবে।"
        example_text = '[{"start_time": "00:02:15", "narration": "At the very beginning of the story, we see Rahim running through a deep, dark forest."}, {"start_time": "00:05:40", "narration": "Suddenly, a mysterious man stands in front of him whom everyone thought died 10 years ago!"}]'
    elif selected_lang == "Hindi":
        lang_instruction = "তুমি একজন জনপ্রিয় হিন্দি (Hindi) মুভি এক্সপ্লেইনার ইউটিউবার। পুরো মুভির গল্পটি আকর্ষণীয় ও সহজ হিন্দি (Hindi - দেবনাগরী বা সাধারণ হিন্দি) ভাষায় সাজিয়ে লেখো। প্রতিটি 'narration' অবশ্যই হিন্দিতে হবে।"
        example_text = '[{"start_time": "00:02:15", "narration": "कहानी की शुरुआत में हम देखते हैं कि रहीम एक घने जंगल के बीच से भाग रहा है।"}, {"start_time": "00:05:40", "narration": "अचानक उसके सामने एक ऐसा इंसान आ खड़ा होता है जिसे १० साल पहले मरा हुआ मान लिया गया था!"}]'
    else:
        lang_instruction = "তুমি একজন জনপ্রিয় বাংলা (Bangla) মুভি এক্সপ্লেইনার ইউটিউবার। পুরো মুভির গল্পটি আকর্ষণীয় ও সহজ বাংলা ভাষায় সাজিয়ে লেখো। প্রতিটি 'narration' অবশ্যই বাংলায় হবে।"
        example_text = '[{"start_time": "00:02:15", "narration": "গল্পের শুরুতেই আমরা দেখতে পাই রহিম এক গভীর জঙ্গলের ভেতর দিয়ে দৌড়াচ্ছে।"}, {"start_time": "00:05:40", "narration": "হঠাৎ তার সামনে এমন এক মানুষ এসে দাঁড়ায় যাকে সে ১০ বছর আগে মৃত ভেবেছিল!"}]'

    prompt = f"""
    {lang_instruction}
    এই পুরো মুভির অডিওটি শুনে পুরো মুভির গল্পটি এমনভাবে সাজিয়ে লেখো যেন দর্শক এক নিঃশ্বাসে পুরো গল্পটি বুঝে যায়।

    নিয়মাবলি:
    ১. আউটপুট অবশ্যই শুধুমাত্র একটি JSON লিস্ট ফরম্যাটে দিবে। অন্য কোনো লেখা দিবে না।
    ২. প্রতিটি অংশে 'narration' ({selected_lang} ভাষায় গল্প বলার স্ক্রিপ্ট, যা পড়তে ৪-৫ সেকেন্ড লাগবে) এবং 'start_time' (মুভির ঠিক ওই দৃশ্যটি শুরু হওয়ার সময় "HH:MM:SS" ফরম্যাটে) থাকবে।
    ৩. মোট ১৫ থেকে ২০টি দৃশ্য (Scenes) তৈরি করবে।

    উদাহরণ ফরম্যাট:
    {example_text}
    """

    print(f"Generating {selected_lang} script...")
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[audio_file, prompt]
    )

    raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    with open("script.json", "w", encoding="utf-8") as f:
        f.write(raw_text)
    print("Script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
