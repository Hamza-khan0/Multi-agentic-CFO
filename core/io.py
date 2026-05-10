import json
import os

def ensure_data_dir(path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)

def save_json(data, path: str):
    ensure_data_dir(path)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

def load_json(path: str):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
