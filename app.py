from flask import Flask, request, jsonify
import json
import os
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS

DATA_FILE = 'videos.json'

# Initialize empty JSON file if it doesn't exist
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump([], f)

def load_videos():
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_videos(videos):
    with open(DATA_FILE, 'w') as f:
        json.dump(videos, f, indent=2)

@app.route('/api/videos', methods=['GET'])
def get_videos():
    return jsonify(load_videos())

@app.route('/api/videos', methods=['POST'])
def add_video():
    videos = load_videos()
    new_video = {
        **request.json,
        'id': str(datetime.now().timestamp()),  # Unique ID
        'createdAt': datetime.now().isoformat()
    }
    videos.append(new_video)
    save_videos(videos)
    return jsonify(new_video), 201

@app.route('/api/videos/<video_id>', methods=['DELETE'])
def delete_video(video_id):
    videos = load_videos()
    videos = [v for v in videos if v['id'] != video_id]
    save_videos(videos)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)