import os
print(os.getenv("GEMINI_API_KEY"))

from google import genai

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
resp = client.models.generate_content(
    model="gemini-2.0-flash", 
    contents="안녕? 너는 잘 동작하니?"
)
print(resp.text)