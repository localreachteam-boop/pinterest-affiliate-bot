import json
import os

class GrowthEngine:
    """
    Skill 5: Multi-Platform Expansion 🌍
    When something works on one platform, the agent spreads it.
    """
    def __init__(self, scheduler):
        self.scheduler = scheduler

    def check_and_expand(self, task_id, views):
        """
        If Pinterest pin > 1000 views
        -> create TikTok version
        -> create Instagram Reel
        -> create YouTube Short
        """
        print(f"🌍 Growth: Checking performance for task {task_id} ({views} views)...")
        if views > 1000:
            print(f"🔥 Viral signal detected! Expanding to other platforms...")
            # In a real scenario, this would trigger new tasks for different platforms
            # For now, we log the expansion
            self.trigger_expansion(task_id, ["TikTok", "Instagram", "YouTube"])
            return True
        return False

    def trigger_expansion(self, task_id, platforms):
        for platform in platforms:
            print(f"📡 Queuing {platform} version for task {task_id}...")
            # self.scheduler.add_to_queue(...)

if __name__ == "__main__":
    # Test stub
    ge = GrowthEngine(None)
    ge.check_and_expand("task_123", 1500)
