import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path

# SET YOUR PATH HERE
VAULT_PATH = Path(".") 
DROP_ZONE = VAULT_PATH / "Inbox"
NEEDS_ACTION = VAULT_PATH / "Needs_Action"

class BronzeWatcher(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            file_path = Path(event.src_path)
            print(f"✨ New file detected: {file_path.name}")
            
            # Create the .md task file for Claude
            task_file = NEEDS_ACTION / f"TASK_{file_path.stem}.md"
            content = f"---\ntype: file_drop\nstatus: pending\n---\n\nNew file dropped: [[{file_path.name}]]\n\nPlease process this file according to the Company_Handbook."
            
            task_file.write_text(content)
            print(f"📝 Created task: {task_file.name}")

if __name__ == "__main__":
    observer = Observer()
    observer.schedule(BronzeWatcher(), str(DROP_ZONE), recursive=False)
    observer.start()
    print(f"👀 Watcher is active! Drop files in {DROP_ZONE}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()