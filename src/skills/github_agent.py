import os
import subprocess
from src.config import Config

class GitHubAgent:
    """
    Skill: GitHub Agent 🛡️
    Handles professional repository management, version control, 
    and mission logging to GitHub.
    """
    def __init__(self):
        self.repo_url = "git@github.com:localreachteam-boop/pinterest-affiliate-bot.git"
        self.ssh_command = f"ssh -i {Config.SSH_KEY_PATH} -o IdentitiesOnly=yes"

    def sync_mission(self, message="Mission Update: Progress snapshot"):
        """Commits and pushes the latest mission progress to GitHub."""
        try:
            print(f"🚀 GitHub: Synchronizing mission to {self.repo_url}...")
            
            # Ensure we are using the correct SSH key
            os.environ["GIT_SSH_COMMAND"] = self.ssh_command
            
            # Stage changes (respecting .gitignore)
            subprocess.run(["git", "add", "."], check=True)
            
            # Commit (only if there are changes)
            status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout
            if not status:
                print("✅ GitHub: No new changes to sync.")
                return True
                
            subprocess.run(["git", "commit", "-m", message], check=True)
            
            # Push
            subprocess.run(["git", "push", "origin", "master"], check=True)
            print("✅ GitHub: Mission synchronized successfully.")
            return True
        except Exception as e:
            print(f"❌ GitHub: Sync failed: {e}")
            return False

    def check_remote_status(self):
        """Checks if the local repo is in sync with GitHub."""
        try:
            os.environ["GIT_SSH_COMMAND"] = self.ssh_command
            subprocess.run(["git", "fetch", "origin"], check=True)
            output = subprocess.run(["git", "status", "-uno"], capture_output=True, text=True).stdout
            return "Your branch is up to date" in output
        except:
            return False

if __name__ == "__main__":
    agent = GitHubAgent()
    agent.sync_mission("Professional Skill Initialization")
