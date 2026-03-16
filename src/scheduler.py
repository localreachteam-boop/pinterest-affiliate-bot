import time
import schedule
import json
import os
import subprocess
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class Scheduler:
    """
    Handles timing and queuing of Pinterest posts.
    """
    def __init__(self, queue_file="data/post_queue.json"):
        self.queue_file = queue_file
        os.makedirs(os.path.dirname(self.queue_file), exist_ok=True)
        if not os.path.exists(self.queue_file):
            with open(self.queue_file, 'w') as f:
                json.dump([], f)

    def add_to_queue(self, tiktok_url, amazon_url, scheduled_time=None):
        """Adds a new task to the local queue."""
        if not scheduled_time:
            scheduled_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
        with open(self.queue_file, 'r') as f:
            queue = json.load(f)
        
        queue.append({
            "tiktok_url": tiktok_url,
            "amazon_url": amazon_url,
            "scheduled_at": scheduled_time,
            "status": "pending"
        })
        
        with open(self.queue_file, 'w') as f:
            json.dump(queue, f, indent=2)
        print(f"✅ Added task to queue for {scheduled_time}")

    def process_pending(self):
        """Checks the queue and runs any pending tasks."""
        now = datetime.now()
        print(f"[{now}] Checking for pending tasks...")
        
        with open(self.queue_file, 'r') as f:
            queue = json.load(f)
        
        updated_queue = []
        new_tasks = []
        for task in queue:
            if task["status"] == "pending":
                scheduled_time = datetime.strptime(task["scheduled_at"], "%Y-%m-%d %H:%M:%S")
                if scheduled_time <= now:
                    print(f"🚀 Executing task: {task['tiktok_url']}")
                    success = self.execute_task(task)
                    if success:
                        task["status"] = "completed"
                        # 🧬 GLOW-UP: Schedule 1-hour Health Check
                        verification_time = (datetime.now() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
                        new_tasks.append({
                            "type": "verification",
                            "product": task.get("product", "Unknown"),
                            "url": task.get("amazon_url"),
                            "scheduled_at": verification_time,
                            "status": "pending"
                        })
                    else:
                        task["status"] = "failed"
            updated_queue.append(task)
        
        updated_queue.extend(new_tasks)
        with open(self.queue_file, 'w') as f:
            json.dump(updated_queue, f, indent=2)

    def execute_task(self, task):
        """Runs the real_test.py logic for the specific URLs."""
        try:
            # We use subprocess to run the tested real_test.py logic
            # This ensures clean environment separation
            env = os.environ.copy()
            # Pass URLs as environment variables or args if real_test.py allowed it
            # For now, let's trigger a specialized internal script or modify real_test
            print(f"Running automation for {task['tiktok_url']}...")
            
            # Note: In a production setup, we would import the logic from src
            # and run it directly here. For this stage, we are integrating 
            # with our established run.sh / real_test.py pattern.
            
            # Example execution:
            cmd = ["./venv/bin/python", "real_test.py"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Task execution successful.")
                return True
            else:
                print(f"❌ Task execution failed: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ Error during execution: {str(e)}")
            return False

    def get_queue_summary(self):
        """Returns a summarized list of tasks for the dashboard."""
        if not os.path.exists(self.queue_file):
            return []
        try:
            with open(self.queue_file, 'r') as f:
                return json.load(f)[-10:] # Return last 10 tasks
        except:
            return []

    def run_continuously(self, interval_seconds=3600):
        """Starts a loop to check the queue periodically."""
        print(f"📅 Scheduler active. Pulse: {interval_seconds}s")
        schedule.every(interval_seconds).seconds.do(self.process_pending)
        
        # Initial check
        self.process_pending()
        
        while True:
            schedule.run_pending()
            time.sleep(1)

if __name__ == "__main__":
    s = Scheduler()
    # If URLs are provided via CLI, add them, otherwise just run
    import sys
    if len(sys.argv) > 2:
        s.add_to_queue(sys.argv[1], sys.argv[2])
    
    s.run_continuously(interval_seconds=60) # Default to 1-minute pulse for testing
