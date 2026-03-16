import os
import sys
from dotenv import load_dotenv

# Add the root directory to sys.path to allow imports from src
sys.path.append(os.getcwd())

from src.agent_manager import AgentManagerCore
from src.dashboard_generator import DashboardGenerator

def refresh():
    load_dotenv()
    print("🔄 Refreshing Alula Intelligence Dashboard...")
    
    # Initialize the manager (this loads the current state/memory)
    manager = AgentManagerCore()
    
    # Perform a quick recheck to populate current stage/blocker
    manager.perform_recheck()
    
    # Generate the new dashboard
    dg = DashboardGenerator()
    dg.generate(manager)
    
    print("✅ Dashboard Updated! Open 'dashboard.html' to see the new features.")

if __name__ == "__main__":
    refresh()
