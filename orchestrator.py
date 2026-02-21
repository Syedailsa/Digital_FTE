import time
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path

# Configuration
VAULT_PATH = Path(r"C:\Users\CZ 3\AI_Employee_Vault")
WATCH_FOLDERS = [
    VAULT_PATH / "Needs_Action",
    VAULT_PATH / "Approved"
]

class TaskHandler(FileSystemEventHandler):
    def on_moved(self, event):
            if not event.is_directory:
                # On a move, the file ends up at 'dest_path'
                print(f"🔄 Detected Move: {Path(event.dest_path).name}")
                self.process_logic(event.dest_path)

    def on_created(self, event):
        if not event.is_directory:
            print(f"✨ Detected New File: {Path(event.src_path).name}")
            self.process_logic(event.src_path)

    def process_logic(self, filepath):
        path = Path(filepath)
        # 1. Ignore system files (like .DS_Store or temporary files)
        if path.suffix != ".md":
            return

        # 2. Logic for when YOU move a file to Approved
        if "Approved" in str(path.parent):
            print(f"✅ APPROVAL TRIGGERED: {path.name}")
            prompt = (
                f"I have manually approved the email draft '{path.name}'. "
                "Use your 'email-executor' skill and the 'gmail' MCP to send it now. "
                "After sending, move the file to /Done."
            )
            self.trigger_claude(prompt)

        # 3. Logic for when the WATCHER drops a new email in
        elif "Needs_Action" in str(path.parent):
            print(f"📩 NEW EMAIL TRIGGERED: {path.name}")
            prompt = (
                f"A new email task '{path.name}' is in /Needs_Action. "
                "Read it, create a Plan.md in /Plans, and save a draft in /Pending_Approval."
            )
            self.trigger_claude(prompt)
    def trigger_claude(self, prompt):
        print("🧠 Waking up Claude...")
        # '-p' ensures Claude runs the command and then exits (Headless mode)
        command = f'bonsai start claude -- "{prompt}"'
        try:
            subprocess.run(command, shell=True, check=True)
            print("✅ Claude task complete.")
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    observer = Observer()
    handler = TaskHandler()
    
    for folder in WATCH_FOLDERS:
        if not folder.exists(): folder.mkdir(parents=True)
        observer.schedule(handler, str(folder), recursive=False)
        
    observer.start()
    print(f"🕵️ Orchestrator is ACTIVE. Watching Needs_Action and Approved...")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()