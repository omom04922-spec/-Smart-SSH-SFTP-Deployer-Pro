import os
import sys
import json

CONFIG_NAME = "upload_config.json"

def get_config_path():
    """Resolves the config path dynamically so settings persist when built as an EXE."""
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        return os.path.join(exe_dir, CONFIG_NAME)
    else:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(script_dir, CONFIG_NAME)

def load_config():
    """Loads configuration settings, creating defaults on first-run."""
    config_file = get_config_path()
    if not os.path.exists(config_file):
        # Empty clean first-run template
        default_config = {
            "ssh": {"host": "", "port": 22, "username": "", "password": ""},
            "paths": {"local_source_path": "", "remote_target_path": ""},
            "options": {"exclude_patterns": [".git", "node_modules", "venv", "__pycache__", "upload_config.json", "upload_project.py"]},
            "commands": [],
            "language": "ar",  # Defaults to Arabic as requested
            "theme": "Dark"
        }
        try:
            with open(config_file, "w", encoding="utf-8") as f:
                json.dump(default_config, f, indent=2)
        except Exception as e:
            print(f"Error creating default config: {e}")
        return default_config
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading config: {e}")
        return {
            "ssh": {"host": "", "port": 22, "username": "", "password": ""},
            "paths": {"local_source_path": "", "remote_target_path": ""},
            "options": {"exclude_patterns": []},
            "commands": [],
            "language": "ar",
            "theme": "Dark"
        }

def save_config_data(config):
    """Saves config data dictionary to config JSON file."""
    config_file = get_config_path()
    try:
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Failed to save config: {e}")
