
import os
import logging
from datetime import date

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024

# Gemini configuration
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
if MODEL in ("gemini-2.5-flash", "gemini-3.8-flash"):
    MODEL = "gemini-3.1-flash-lite"

client = (
    genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(
            timeout=30_000,
            retry_options=types.HttpRetryOptions(attempts=2),
        ),
    )
    if API_KEY
    else None
)

logging.basicConfig(level=logging.INFO)

CATEGORIES = [
    "Leave Letter",
    "Request Letter",
    "Resignation Letter",
    "Complaint Letter",
    "Formal Letter",
    "Informal Letter",
    "Apology Letter",
    "Thank You Letter",
    "Job Application Letter"
]

TONES = [
    "Formal",
    "Informal",
    "Professional",
    "Friendly"
]

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate_letter():

    if client is None:
        return jsonify({
            "error": "Gemini API key is missing. Check your .env file."
        }), 500

    data = request.get_json(silent=True) or {}

    category = str(data.get("category", "")).strip()
    tone = str(data.get("tone", "")).strip()
    name = str(data.get("name", "")).strip()
    recipient = str(data.get("recipient", "")).strip()
    reason = str(data.get("reason", "")).strip()
    duration = str(data.get("duration", "")).strip()
    language = str(data.get("language", "English")).strip()
    leave_days = None
    leave_start_date = None
    leave_end_date = None

    # Validate inputs
    if category not in CATEGORIES:
        return jsonify({"error": "Invalid letter category."}), 400

    if tone not in TONES:
        return jsonify({"error": "Invalid writing tone."}), 400

    if not name or not recipient or not reason:
        return jsonify({
            "error": "Name, recipient and reason are required."
        }), 400

    if (
        len(name) > 100
        or len(recipient) > 150
        or len(reason) > 3000
        or len(duration) > 100
    ):
        return jsonify({"error": "Input is too long."}), 400

    if language not in ["English", "Telugu", "Hindi"]:
        return jsonify({"error": "Unsupported language."}), 400

    if category == "Leave Letter":
        leave_days_value = data.get("leave_days", "")
        if isinstance(leave_days_value, bool) or not str(leave_days_value).strip().isdigit():
            return jsonify({"error": "Enter a valid number of leave days."}), 400

        leave_days = int(leave_days_value)
        if not 1 <= leave_days <= 365:
            return jsonify({"error": "Leave days must be between 1 and 365."}), 400

        if leave_days == 1:
            leave_date_value = str(data.get("leave_date", "")).strip()
            if not leave_date_value:
                return jsonify({"error": "Select the leave date."}), 400
            try:
                leave_start_date = leave_end_date = date.fromisoformat(leave_date_value)
            except ValueError:
                return jsonify({"error": "Enter a valid leave date."}), 400
        else:
            leave_start_value = str(data.get("leave_start_date", "")).strip()
            leave_end_value = str(data.get("leave_end_date", "")).strip()
            if not leave_start_value or not leave_end_value:
                return jsonify({
                    "error": "Select both the leave start and end dates."
                }), 400
            try:
                leave_start_date = date.fromisoformat(leave_start_value)
                leave_end_date = date.fromisoformat(leave_end_value)
            except ValueError:
                return jsonify({"error": "Enter valid leave start and end dates."}), 400
            if leave_end_date < leave_start_date:
                return jsonify({"error": "End date cannot be before start date."}), 400

    today = date.today().strftime("%B %d, %Y").replace(" 0", " ")
    leave_details = ""
    if category == "Leave Letter":
        leave_details = (
            f"Number of leave days: {leave_days}\n"
            f"Leave start date: {leave_start_date.isoformat()}\n"
            f"Leave end date: {leave_end_date.isoformat()}"
        )
    duration_text = (
        f"{leave_days} day(s)"
        if leave_days is not None
        else duration or "Not specified"
    )

    prompt = f"""
You are an expert AI letter-writing assistant.

Generate a complete and original letter using the following details.

Category: {category}
Tone: {tone}
Sender: {name}
Recipient: {recipient}
Reason: {reason}
Letter date: {today}
Duration: {duration_text}
{leave_details}
Language: {language}

Instructions:
1. Generate a complete letter.
2. Include an appropriate subject.
3. Include greeting and closing.
4. Include the letter date listed above near the top.
5. For a leave letter, use the supplied leave date or date range exactly.
6. Use correct grammar and professional formatting.
7. Do not invent dates or personal details.
8. Follow the requested writing tone.
9. Make the letter ready for editing.
10. Return only the generated letter.
"""

    try:

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        letter = (response.text or "").strip()

        if not letter:
            return jsonify({
                "error": "Gemini returned an empty response. Try again."
            }), 502

        return jsonify({
            "success": True,
            "letter": letter
        })

    except Exception as error:

        app.logger.exception("Gemini generation error")

        return jsonify({
            "error": f"{type(error).__name__}: {str(error)}"
        }), 502


if __name__ == "__main__":
    app.run(debug=True)
