# Final Week Survival | ITM 352 F26 Assignment 4
# Ziyan He and Ziling He
# Read and save accounts and game progress in JSON files.
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SAVE_DIR = BASE_DIR / "saves"

# Only one request should update a save file at a time.
# AI assistance: ChatGPT suggested using a file lock to protect saved data.
FILE_LOCK = Lock()

# Get the current time in UTC so we can save it in JSON.
def current_time():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

# read data from Json
def read_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return default
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise OSError("The JSON file could not be read.") from error

# AI assistance: ChatGPT helped use temporary files and os.replace() to reduce the risk of damaged saves.
def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=path.parent, delete=False) as file:
            temp_path = Path(file.name)
            json.dump(data, file, indent=4, ensure_ascii=False)
        os.replace(temp_path, path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()

#check if the username is valid
def valid_username(username):
    if not isinstance(username, str) or not 3 <= len(username) <= 20:
        return False
    for letter in username:
        if letter not in "abcdefghijklmnopqrstuvwxyz0123456789_":
            return False
    return True

#load the user data from the JSON file and validate its structure and contents.
def load_users():
    users = read_json(DATA_DIR / "users.json", {})
    if not isinstance(users, dict):
        raise OSError("Invalid account file.")
    for username, user in users.items():
        if not valid_username(username) or not isinstance(user, dict):
            raise OSError("Invalid account record.")
        if not isinstance(user.get("password_hash"), str):
            raise OSError("Invalid password record.")
    return users

#register a new user by validating the username and password, checking for duplicates, and saving the new user data to the JSON file.
def register_user(username, password, confirmation):
    if not valid_username(username):
        return "Use 3–20 letters, numbers, or underscores for your username."
    if not 8 <= len(password) <= 128:
        return "Your password must contain 8–128 characters."
    if password != confirmation:
        return "The passwords do not match."

    with FILE_LOCK:
        users = load_users()
        if username in users:
            return "That username is already taken."
        users[username] = {
            "password_hash": generate_password_hash(password),
            "created_at": current_time()
        }
        write_json(DATA_DIR / "users.json", users)
    return ""

# Check if the username and password are correct.
def authenticate_user(username, password):
    if not valid_username(username) or not 8 <= len(password) <= 128:
        return False
    users = load_users()
    if username not in users:
        return False
    return check_password_hash(users[username]["password_hash"], password)

# Give each player their own JSON save file.
def player_path(username):
    if not valid_username(username):
        raise OSError("Invalid username.")
    return SAVE_DIR / (username + ".json")

# Load the current game and the history of finished games.
def load_player(username):
    default = {"schema_version": 1, "game": None, "history": [], "updated_at": None}
    record = read_json(player_path(username), default)
    if not isinstance(record, dict) or record.get("schema_version") != 1:
        raise OSError("Invalid save file.")
    if "game" not in record or not isinstance(record.get("history"), list):
        raise OSError("Missing game or history information.")
    if record.get("updated_at") is not None and not isinstance(record["updated_at"], str):
        raise OSError("Invalid save time.")
    required = ["game_id", "player_name", "character_type", "gpa", "money",
                "energy", "happiness", "finished_at"]
    for result in record["history"]:
        if not isinstance(result, dict):
            raise OSError("Invalid game history.")
        for key in required:
            if key not in result:
                raise OSError("Incomplete game history.")
    return record

# Update the save time and write the player record to JSON.
def save_player(username, record):
    record["updated_at"] = current_time()
    write_json(player_path(username), record)

