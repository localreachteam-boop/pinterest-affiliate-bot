import json
import os
from datetime import datetime
from src.scheduler import Scheduler

class Dashboard:
    """
    A simple CLI dashboard to monitor the status of scheduled posts.
    """
    def __init__(self, queue_file="data/post_queue.json"):
        self.queue_file = queue_file

    def display_status(self):
        """Displays the current queue in a readable table format."""
        if not os.path.exists(self.queue_file):
            print("📭 Queue is empty. No posts scheduled.")
            return

        with open(self.queue_file, 'r') as f:
            queue = json.load(f)

        if not queue:
            print("📭 Queue is empty.")
            return

        print("\n=== 📊 Pinterest & LinkedIn Bot Dashboard ===")
        print(f"{'Platform':<12} | {'Status':<10} | {'Scheduled For':<20} | {'Product/URL'}")
        print("-" * 75)

        for item in queue:
            # Note: This assumes we store platform info in the queue
            platform = item.get("platform", "Multi")
            status = item.get("status", "pending")
            time = item.get("scheduled_at", "N/A")
            url = item.get("amazon_url", "N/A")[:30] + "..."
            
            status_icon = "⏳" if status == "pending" else "✅" if status == "completed" else "❌"
            print(f"{platform:<12} | {status_icon} {status:<8} | {time:<20} | {url}")
        
        print("-" * 75)
        print(f"Total Tasks: {len(queue)}")

if __name__ == "__main__":
    dash = Dashboard()
    dash.display_status()
