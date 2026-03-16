import json
import os

class CompetitorIntelligence:
    """
    Skill: COMPETITOR_INTELLIGENCE 👁️
    Purpose: Study top-performing creators and inject their success patterns into the engine.
    Featured Benchmark: 'Hustle with George', 'Kaelimae', 'Aesthetic Home'.
    """
    def __init__(self, insights_path="memory/knowledge_base/competitor_insights.json"):
        self.insights_path = insights_path
        os.makedirs(os.path.dirname(self.insights_path), exist_ok=True)
        self.kb = self.load_kb()

    def load_kb(self):
        if os.path.exists(self.insights_path):
            with open(self.insights_path, 'r') as f:
                return json.load(f)
        
        # Default Knowledge Base of Top Creator Patterns
        default_kb = {
            "top_creators": [
                {
                    "name": "Kaelimae / Home Aesthetic",
                    "hook_patterns": ["POV: You just found the...", "Restock with me", "Amazon Home Must-Haves"],
                    "visual_style": "Minimalist, High Brightness, ASMR-style cuts",
                    "cta_style": "Link in bio for all finds"
                },
                {
                    "name": "Hustle with George",
                    "hook_patterns": ["Top 3 Amazon Finds", "This product is a game changer", "Stop doing X, try this instead"],
                    "visual_style": "Educational, Problem-Solution, Text-heavy overlays",
                    "cta_style": "Direct value-add in caption"
                }
            ],
            "global_patterns": {
                "high_click_keywords": ["Game Changer", "Aesthetic", "Viral", "Must-Have", "Amazon Find"],
                "color_palette_suggestion": "Warm, High-Contrast, Professional lighting"
            }
        }
        self.save_kb(default_kb)
        return default_kb

    def save_kb(self, data):
        with open(self.insights_path, 'w') as f:
            json.dump(data, f, indent=2)

    def get_benchmark_prompt_injection(self):
        """
        Generates a text block to inject into AI prompts for competitor alignment.
        """
        creators = self.kb.get("top_creators", [])
        patterns = []
        for c in creators:
            patterns.append(f"- {c['name']} style: uses hooks like {', '.join(c['hook_patterns'][:2])}")
        
        injection = "COMPETITOR BENCHMARK INSIGHTS:\n"
        injection += "\n".join(patterns)
        injection += f"\nHigh-Click Keywords: {', '.join(self.kb['global_patterns']['high_click_keywords'])}"
        return injection

if __name__ == "__main__":
    ci = CompetitorIntelligence()
    print(ci.get_benchmark_prompt_injection())
