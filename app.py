
from flask import Flask, jsonify
from flask_cors import CORS
import os
import json
from pathlib import Path

app = Flask(__name__)
CORS(app)

# Path to the JSON data file (relative to this file)
DATA_PATH = Path(__file__).parent / 'data' / 'processed' / 'channel_info.json'

@app.route('/api/data', methods=['GET'])
def get_data():
    if not DATA_PATH.exists():
        app.logger.error(f"Data file not found: {DATA_PATH}")
        return jsonify({'error': 'Data file not found'}), 404
    try:
        with open(DATA_PATH, encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        app.logger.error(f"Error reading data file: {e}")
        return jsonify({'error': 'Failed to read data file'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
