import json
import os

class NicheScoring:
    """
    Skill 2: Niche Scoring 🧮
    The agent evaluates every niche before committing.
    Formula: Opportunity Score = Demand × Viral Potential × Product Availability ÷ Competition
    """
    def __init__(self, data_dir="data/niches"):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)

    def evaluate(self, trend):
        """
        Evaluates a trend and returns a score.
        In a real scenario, this would involve secondary lookups for competition.
        """
        print(f"🧮 Scoring: Evaluating niche '{trend['topic']}'...")
        
        # Simplified scoring logic for the agent
        demand = 9.0 if trend['platform'] == "Amazon" else 8.0
        viral_potential = 9.5 if trend['platform'] == "TikTok" else 7.0
        product_availability = 10.0 # High because we are using Amazon
        competition = 5.0 # Baseline
        
        score = (demand * viral_potential * product_availability) / (competition * 20) # Normalize to 10
        score = min(round(score, 1), 10.0)
        
        evaluation = {
            "niche": trend['topic'],
            "demand": "High" if demand > 8 else "Medium",
            "competition": "Medium",
            "visual_demonstration": "Excellent",
            "score": score,
            "decision": "APPROVED" if score >= 7.5 else "IGNORED"
        }
        
        return evaluation

    def process_trends(self, trends):
        approved = []
        for trend in trends:
            eval_result = self.evaluate(trend)
            if eval_result["decision"] == "APPROVED":
                approved.append(eval_result)
        
        # Save results
        with open(os.path.join(self.data_dir, "approved_niches.json"), 'w') as f:
            json.dump(approved, f, indent=2)
            
        return approved

if __name__ == "__main__":
    scorer = NicheScoring()
    sample_trend = {"topic": "Cordless Pressure Washer", "platform": "Amazon"}
    print(json.dumps(scorer.evaluate(sample_trend), indent=2))
