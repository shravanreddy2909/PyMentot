
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Check your .env file.")

# Connect to Gemini
client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


def ask_tutor(question):

    prompt = f"""
    You are PyMentor, a friendly Python tutor for beginners.

    Rules:
    1. Explain concepts in simple language.
    2. Give step-by-step explanations.
    3. Include small Python examples where useful.
    4. Explain technical terms.
    5. Encourage students to understand the logic.

    Student question: {question}
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text


if __name__ == "__main__":
    question = input("Ask PyMentor: ")

    try:
        answer = ask_tutor(question)
        print("\n===== PyMentor AI Tutor =====")
        print(answer)

    except Exception as error:
        print("Gemini API error:", error)
