import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def test_api():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ Error: GOOGLE_API_KEY not found in .env")
        return

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-flash-latest')
        response = model.generate_content("Hello, are you responding? Answer with 'YES' if you are.")
        print(f"✅ API Response: {response.text.strip()}")
    except Exception as e:
        print(f"❌ API Test Failed: {str(e)}")

if __name__ == "__main__":
    test_api()
