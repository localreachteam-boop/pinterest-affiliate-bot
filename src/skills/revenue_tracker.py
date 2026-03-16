import json
import os
from datetime import datetime

class RevenueTracker:
    """
    Skill 11: Revenue Tracking 💰
    Tracks clicks, conversions, and revenue signals.
    """
    def __init__(self, data_file="data/revenue_stats.json"):
        self.data_file = data_file
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        if not os.path.exists(self.data_file):
            self.save_stats({
                "total_clicks": 0,
                "conversions": 0,
                "estimated_revenue": 0.0,
                "history": []
            })

    def load_stats(self):
        with open(self.data_file, 'r') as f:
            return json.load(f)

    def save_stats(self, stats):
        with open(self.data_file, 'w') as f:
            json.dump(stats, f, indent=2)
            
        # Aligned with CORE_DOCTRINE Tracking Worker
        metrics_file = "metrics/latest.json"
        winners_file = "metrics/winners.json"
        os.makedirs("metrics", exist_ok=True)
        
        with open(metrics_file, 'w') as f:
            json.dump(stats, f, indent=2)
            
        # Determine "Winners": Niches/Products with > 1 unit or high clicks
        winners = [h for h in stats["history"] if h.get("type") == "conversion" or h.get("value", 0) > 0]
        # Or just top performers by click count
        # For simplicity, we'll just store products with any signals as potential winners for now
        with open(winners_file, 'w') as f:
            json.dump(winners, f, indent=2)

    def record_signal(self, product, signal_type, value=0):
        """Signals: click, conversion, cart."""
        stats = self.load_stats()
        
        if signal_type == "click":
            stats["total_clicks"] += 1
        elif signal_type == "conversion":
            stats["conversions"] += 1
            stats["estimated_revenue"] += value

        event = {
            "timestamp": datetime.now().isoformat(),
            "product": product,
            "type": signal_type,
            "value": value
        }
        stats["history"].append(event)
        self.save_stats(stats)
        print(f"💰 Revenue Signal: {signal_type} recorded for {product}.")

    def get_summary(self):
        stats = self.load_stats()
        return {
            "clicks": stats["total_clicks"],
            "orders": stats["conversions"],
            "revenue": f"${stats['estimated_revenue']:.2f}",
            "cr": f"{(stats['conversions']/stats['total_clicks']*100 if stats['total_clicks'] > 0 else 0):.1f}%"
        }

if __name__ == "__main__":
    rt = RevenueTracker()
    rt.record_signal("Ninja Slushi", "click")
    print(rt.get_summary())
