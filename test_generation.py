import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
if model in ("gemini-2.5-flash", "gemini-3.8-flash"):
    model = "gemini-3.1-flash-lite"

try:
    response = client.models.generate_content(
        model=model,
        contents="Write a short formal leave letter."
    )

    print("SUCCESS!")
    print(response.text)

except Exception as error:
    print("FAILED!")
    print("Error type:", type(error).__name__)
    print("Error details:", str(error))