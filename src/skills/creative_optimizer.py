import random

class CreativeOptimizer:
    """
    Skill: CREATIVE_OPTIMIZER 🎨
    Focuses on improving Clicks and Conversions by refining Pinterest metadata
    and suggesting high-impact visual hooks.
    """
    def __init__(self, ai_generator):
        self.ai = ai_generator

    def optimize_metadata(self, metadata, product_details):
        """
        Enhances existing metadata with high-conversion hooks.
        """
        # --- Randomized Viral Hook Logic (Originality Enhancement) ---
        viral_prefixes = ["LIFESAVING", "MUST HAVE", "GAME CHANGER", "NEED THIS", "AMAZON FIND", "VIRAL HACK", "BEST SELL-OUT"]
        chosen_prefix = random.choice(viral_prefixes)
        
        # Improvement: Explicitly add a "Save" and "Price" trigger
        metadata['title'] = "🔥 " + metadata['title']
        if "#ad" not in metadata['description']:
            metadata['description'] += " #ad"
        
        # Suggest a short viral hook for CreativeStudio (max 3-4 words)
        # We aim for: [PREFIX] + [CORE PRODUCT NAME]
        p_name = product_details.get('name', product_details.get('title', 'FIND')).split()[0] # Take first word for punchiness
        metadata['visual_hook'] = f"{chosen_prefix}: {p_name.upper()}"
        
        metadata['cta_overlay'] = "Shop Best Selling Deals Today"
        return metadata

    def sugget_account_strategy(self):
        """
        Returns a strategic guide for account setup to attract more users.
        """
        return {
            "boards": [
                "Viral Kitchen Gadgets (High Intent)",
                "Problem-Solving Home Finds",
                "Aesthetic Life Hacks",
                "Hidden Amazon Gems"
            ],
            "bio_keywords": "Amazon Finds, Home Inspo, Viral Gadgets, Daily Life Hacks",
            "posting_frequency": "3-5 Pins per day (Spaced out)",
            "engagement_rule": "Repin 1 trending item in your niche for every 3 original posts to build authority."
        }

if __name__ == "__main__":
    from src.ai_generator import AIGenerator
    opt = CreativeOptimizer(AIGenerator())
    print("Optimization Skill Ready.")
