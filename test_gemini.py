
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: Gemini API key not found")
    raise SystemExit(1)

try:
    client = genai.Client(api_key=api_key)

    print("Checking available Gemini models...\n")

    for model in client.models.list():
        methods = model.supported_actions or []

        if "generateContent" in methods:
            print("Model:", model.name)

except Exception as error:
    print("MODEL LIST ERROR")
    print("Type:", type(error).__name__)
    print("Details:", str(error))
