import json
import os

class PatternIntelligence:
    """
    Skill 4: Viral Pattern Detection 🔬
    Learns what type of content spreads fast.
    """
    def __init__(self, memory_dir="memory/knowledge_base"):
        self.memory_dir = memory_dir
        os.makedirs(self.memory_dir, exist_ok=True)
        self.patterns_file = os.path.join(self.memory_dir, "viral_patterns.json")
        
        if not os.path.exists(self.patterns_file):
            self.save_patterns([
                {
                    "hook": "Amazon find you didn't know you needed",
                    "performance": 1.4, # in millions
                    "platform": "TikTok"
                },
                {
                    "hook": "This simple tool changed my life",
                    "performance": 0.8,
                    "platform": "Pinterest"
                }
            ])

    def save_patterns(self, patterns):
        with open(self.patterns_file, 'w') as f:
            json.dump(patterns, f, indent=2)

    def get_best_hook(self, platform="TikTok"):
        with open(self.patterns_file, 'r') as f:
            patterns = json.load(f)
        
        # Filter by platform and sort by performance
        plat_patterns = [p for p in patterns if p["platform"] == platform]
        if not plat_patterns:
            return "Check this out!"
            
        return sorted(plat_patterns, key=lambda x: x["performance"], reverse=True)[0]["hook"]

    def learn_from_results(self, logs):
        """Update patterns based on a list of mission logs."""
        print(f"🔬 Intelligence: Processing {len(logs)} logs for pattern optimization...")
        # For now, we simulate learning from logs by looking for 'distribution_attempt' successes
        for entry in logs:
            if entry.get("event") == "distribution_attempt" and entry.get("data", {}).get("status") == "processed":
                # In a real scenario, we'd check views/clicks here
                product = entry["data"].get("product", "Unknown")
                print(f"📈 Learned: High authority signal for '{product}'")
        return True

if __name__ == "__main__":
    pi = PatternIntelligence()
    print(f"Recommended hook: {pi.get_best_hook()}")
