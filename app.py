from flask import Flask, request, jsonify
from flask_httpauth import HTTPBasicAuth
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
from datetime import datetime
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {"origins": ["https://30-fajr.vercel.app", "http://localhost:3000"]}
})
auth = HTTPBasicAuth()

# Configuration
DATA_FILE = 'data/videos.json'
HISTORY_FILE = 'data/history.json'
USERS = {
    "admin": generate_password_hash("admin123"),
    "editor": generate_password_hash("editor123")
}

# Authentication setup
@auth.verify_password
def verify_password(username, password):
    if username in USERS and check_password_hash(USERS[username], password):
        return username
    return None

# Helper functions
def load_data():
    os.makedirs('data', exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w') as f:
            json.dump([], f)
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'w') as f:
            json.dump([], f)
    
    with open(DATA_FILE, 'r') as f:
        videos = json.load(f)
    with open(HISTORY_FILE, 'r') as f:
        history = json.load(f)
    return videos, history

def save_data(videos, history):
    with open(DATA_FILE, 'w') as f:
        json.dump(videos, f, indent=2)
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

def log_action(username, action, video_data=None):
    videos, history = load_data()
    history.append({
        "timestamp": datetime.now().isoformat(),
        "username": username,
        "action": action,
        "data": video_data
    })
    save_data(videos, history)

# API Routes
@app.route('/api/videos', methods=['GET'])
@auth.login_required
def get_videos():
    videos, _ = load_data()
    return jsonify(videos)

@app.route('/api/videos', methods=['POST'])
@auth.login_required
def add_video():
    videos, history = load_data()
    new_video = request.json
    videos.append(new_video)
    log_action(auth.current_user(), "add", new_video)
    save_data(videos, history)
    return jsonify(new_video), 201

@app.route('/api/videos/<int:index>', methods=['DELETE'])
@auth.login_required
def delete_video(index):
    videos, history = load_data()
    if index < 0 or index >= len(videos):
        return jsonify({"error": "Invalid index"}), 404
    deleted = videos.pop(index)
    log_action(auth.current_user(), "delete", deleted)
    save_data(videos, history)
    return jsonify(deleted)

@app.route('/api/history', methods=['GET'])
@auth.login_required
def get_history():
    _, history = load_data()
    return jsonify(history)

if __name__ == '__main__':
    app.run(debug=True)