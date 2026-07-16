import json
from datetime import datetime
from pathlib import Path


# Save albie_memory.json in the same folder as memory.py.
MEMORY_FILE = Path(__file__).resolve().parent / "albie_memory.json"


def load_memory():
    if not MEMORY_FILE.exists():
        return {"notes": []}

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=2)


def add_note(text):
    memory = load_memory()
    now = datetime.now()

    memory["notes"].append({
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%I:%M %p"),
        "text": text,
    })

    save_memory(memory)


def get_recent_notes():
    memory = load_memory()
    return memory.get("notes", [])[-20:]