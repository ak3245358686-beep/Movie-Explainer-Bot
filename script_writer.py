import os
import json
from google import genai

def generate_movie_script():
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    
    with open("subtitle.srt", "r", encoding="utf-8", errors="ignore") as f:
        srt_text = f.read()[:35000]

    prompt = f"""
    তুমি একজন জনপ্রিয় বাংলা মুভি এক্সপ্লেইনার ইউটিউবার। নিচের সাবটাইটেল পড়ে পুরো মুভির গল্পটি এমনভাবে বাংলায় সাজিয়ে লেখো যেন দর্শক এক নিঃশ্বাসে পুরো ভিডিও দেখে।
    
    নিয়মাবলি:
    ১. আউটপুট অবশ্যই শুধুমাত্র একটি JSON লিস্ট ফরম্যাটে দিবে। অন্য কোনো লেখা দিবে না।
    ২. প্রতিটি অংশে 'narration' (বাংলায় গল্প বলার স্ক্রিপ্ট, যা পড়তে ৪-৫ সেকেন্ড লাগবে) এবং 'start_time' (সাবটাইটেল অনুযায়ী ওই দৃশ্যের শুরুর সময় HH:MM:SS ফরম্যাটে) থাকবে।
    ৩. মোট ১৫ থেকে ২০টি দৃশ্য (Scenes) তৈরি করবে।
    
    উদাহরণ ফরম্যাট:
    [
      {{"start_time": "00:02:15", "narration": "গল্পের শুরুতেই আমরা দেখতে পাই রহিম এক গভীর জঙ্গলের ভেতর দিয়ে দৌড়াচ্ছে।"}},
      {{"start_time": "00:05:40", "narration": "হঠাৎ তার সামনে এমন এক মানুষ এসে দাঁড়ায় যাকে সে ১০ বছর আগে মৃত ভেবেছিল।"}}
    ]

    সাবটাইটেল:
    {srt_text}
    """

    response = client.models.generate_content(
                model="gemini-3.5-flash-lite",


        contents=prompt,
    )
    
    raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    with open("script.json", "w", encoding="utf-8") as f:
        f.write(raw_text)
    print("Script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
