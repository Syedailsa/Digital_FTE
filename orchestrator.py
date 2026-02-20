import time
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path

# Configuration
VAULT_PATH = Path(".")
WATCH_FOLDER = VAULT_PATH / "Needs_Action"

class TaskHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith(".md"):
            print(f"🚀 New task detected: {Path(event.src_path).name}")
            self.trigger_claude()

    def trigger_claude(self):
            print("🧠 Waking up Claude via Bonsai...")
            try:
                # The specific prompt for the task
                instruction = "Check the Needs_Action folder, process all tasks per the Company_Handbook, and move completed tasks to /Done."
                
                # Use 'bonsai start claude --' followed by the prompt. 
                # This often bypasses the 'Raw Mode' requirement because it treats it as a single execution.
                command = f'bonsai start claude -- "{instruction}"'
                
                # We use subprocess.run but avoid piping (echo) which triggers the Raw Mode error
                subprocess.run(command, shell=True, check=True)
                
                print("✅ Claude has finished the task and is back to sleep.")
            except Exception as e:
                print(f"❌ Error triggering Claude: {e}")

if __name__ == "__main__":
    if not WATCH_FOLDER.exists():
        WATCH_FOLDER.mkdir(parents=True)
        
    observer = Observer()
    observer.schedule(TaskHandler(), str(WATCH_FOLDER), recursive=False)
    observer.start()
    print(f"🕵️ Orchestrator is running. Watching {WATCH_FOLDER}...")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()