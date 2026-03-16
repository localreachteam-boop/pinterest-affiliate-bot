import psutil
import time
import os
from datetime import datetime

class SystemMonitor:
    """
    Skill: SYSTEM_MONITOR 🖥️
    Monitors CPU and Memory usage and triggers alerts on spikes.
    """
    def __init__(self, cpu_threshold=80.0, mem_threshold=85.0, disk_threshold=90.0, cooldown_minutes=15):
        self.cpu_threshold = cpu_threshold
        self.mem_threshold = mem_threshold
        self.disk_threshold = disk_threshold
        self.cooldown_minutes = cooldown_minutes
        self.last_alert_time = 0
        
    def check_resources(self):
        """
        Checks for resource spikes.
        Returns (is_spike, report_message)
        """
        cpu_usage = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        mem_usage = memory.percent
        disk = psutil.disk_usage('/')
        disk_usage = disk.percent
        
        is_spike = False
        reasons = []
        
        if cpu_usage > self.cpu_threshold:
            is_spike = True
            reasons.append(f"CPU usage at {cpu_usage}% (Threshold: {self.cpu_threshold}%)")
            
        if mem_usage > self.mem_threshold:
            is_spike = True
            reasons.append(f"Memory usage at {mem_usage}% (Threshold: {self.mem_threshold}%)")
            
        if disk_usage > self.disk_threshold:
            is_spike = True
            reasons.append(f"Disk usage at {disk_usage}% (Threshold: {self.disk_threshold}%)")
            
        if is_spike:
            # Check cooldown
            current_time = time.time()
            if current_time - self.last_alert_time < (self.cooldown_minutes * 60):
                print(f"🕵️ SystemMonitor: Spike detected but in cooldown. ({', '.join(reasons)})")
                return False, ""
            
            self.last_alert_time = current_time
            report = f"🚨 **RESOURCE SPIKE DETECTED** 🚨\n\n"
            report += "\n".join([f"- {r}" for r in reasons])
            report += f"\n\n**Details:**\n- CPU: {cpu_usage}%\n- RAM: {mem_usage}% ({memory.used // (1024*1024)}MB / {memory.total // (1024*1024)}MB)\n- Disk: {disk_usage}% ({disk.used // (1024*1024*1024)}GB / {disk.total // (1024*1024*1024)}GB)"
            return True, report
            
        return False, ""

if __name__ == "__main__":
    monitor = SystemMonitor(cpu_threshold=10.0, mem_threshold=10.0) # Low threshold for testing
    spike, msg = monitor.check_resources()
    if spike:
        print(f"SPIKE REPORT:\n{msg}")
    else:
        print("System normal.")
