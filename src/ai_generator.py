import google.generativeai as genai
import os
import re
import json
import requests
import random
from dotenv import load_dotenv
from src.skills.competitor_intelligence import CompetitorIntelligence

load_dotenv()

class AIGenerator:
    """
    Generates SEO-optimized Pinterest titles and descriptions using Gemini or OpenRouter.
    """
    def __init__(self):
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        self.gemini_model = None
        self.competitor_intel = CompetitorIntelligence()
        
        if self.google_api_key:
            try:
                print("Connecting to Gemini AI...")
                genai.configure(api_key=self.google_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                print("✅ Gemini AI Provider initialized.")
            except Exception as e:
                print(f"⚠️ Gemini init failed: {e}")

        if self.openrouter_api_key:
            print("✅ OpenRouter AI Provider initialized.")
        
        if not self.gemini_model and not self.openrouter_api_key:
            print("❌ No AI providers configured (Gemini or OpenRouter).")

    def generate_pinterest_metadata(self, product_details, tiktok_context=""):
        """
        Generates a title and description for a Pinterest Pin.
        """
        prompt = f"""
        Act as a Pinterest SEO expert. I have an Amazon product and a related TikTok video.
        Product: {product_details.get('name', product_details.get('title', 'Unknown'))}
        Features: {', '.join(product_details.get('features', [])) if isinstance(product_details.get('features'), list) else product_details.get('features', '')}
        Visual Context: {product_details.get('visual_demonstration', 'Professional product image')}
        TikTok Context: {tiktok_context}
        
        {self.competitor_intel.get_benchmark_prompt_injection()}
        
        Generate:
        1. A catchy Pinterest Pin Title (max 100 chars).
        2. A keyword-rich Pinterest Pin Description (max 500 chars) including relevant hashtags.
        
        CRITICAL: Follow survival safety rules. You MUST include an affiliate disclosure like '#ad' or '#commissionsearned' at the end of the description.
        
        Return the result as JSON:
        {{
            "title": "...",
            "description": "..."
        }}
        """

        # 1. Try Gemini
        if self.gemini_model:
            try:
                response = self.gemini_model.generate_content(prompt)
                res_json = self._parse_json(response.text)
                res_json["ai_model"] = "gemini-1.5-flash"
                return res_json
            except Exception as e:
                print(f"⚠️ Gemini generation failed: {e}. Falling back...")

        # 2. Try OpenRouter
        if self.openrouter_api_key:
            try:
                response = requests.post(
                    url="https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.openrouter_api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://github.com/maziwa-engine", # Optional
                        "X-Title": "Maziwa Engine" # Optional
                    },
                    data=json.dumps({
                        "model": "meta-llama/llama-3.1-8b-instruct:free",
                        "messages": [{"role": "user", "content": prompt}]
                    }),
                    timeout=30
                )
                if response.status_code == 200:
                    data = response.json()
                    content = data['choices'][0]['message']['content']
                    res_json = self._parse_json(content)
                    res_json["ai_model"] = "llama-3.1-8b (OpenRouter)"
                    return res_json
                else:
                    print(f"⚠️ OpenRouter Error: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"⚠️ OpenRouter generation failed: {e}")

        # Fallback to Mock with Randomized Visual Variety
        prefixes = ["Viral Find:", "Must-Have:", "Amazon Gem:", "Life-Saver:", "Obsessed:", "Smart Find:", "Hidden Gem:", "POV: Needed this!"]
        prefix = random.choice(prefixes)
        
        return {
            "title": f"{prefix} {product_details.get('name', product_details.get('title', 'Find'))[:50]}",
            "description": f"Obsessed with this {product_details.get('name', 'cool find')}! So useful for your daily life. #amazonfinds #homedecor #ad",
            "ai_model": "Mock Fallback (Randomized)"
        }

    def generate_text(self, prompt, model="meta-llama/llama-3.1-8b-instruct:free"):
        """
        Generic text generation helper.
        """
        # 1. Try Gemini
        if self.gemini_model:
            try:
                response = self.gemini_model.generate_content(prompt)
                return response.text
            except Exception as e:
                print(f"⚠️ Gemini generation failed: {e}. Falling back...")

        # 2. Try OpenRouter
        if self.openrouter_api_key:
            try:
                response = requests.post(
                    url="https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.openrouter_api_key}",
                        "Content-Type": "application/json"
                    },
                    data=json.dumps({
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}]
                    }),
                    timeout=30
                )
                if response.status_code == 200:
                    data = response.json()
                    return data['choices'][0]['message']['content']
            except Exception as e:
                print(f"⚠️ OpenRouter generation failed: {e}")

        return "Generating helpful content..."

    def _parse_json(self, text):
        try:
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            return {"title": "Error generating title", "description": text}
        except Exception as e:
            print(f"❌ JSON Parse Error: {e}")
            return {"title": "Error parsing AI response", "description": text}

if __name__ == "__main__":
    gen = AIGenerator()
    # Mock data
    mock_product = {"title": "Ergonomic Office Chair", "features": ["Lumbar support", "Breathable mesh"]}
    metadata = gen.generate_pinterest_metadata(mock_product)
    print(metadata)
