# external_forwarder.py (Deploy this on Vercel)
from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# --- CONFIGURATION (MUST BE CORRECTLY SET IN YOUR VERCEL ENVIRONMENT) ---
# Replace with the actual public IP/DNS and port of your VPS/PC
LOCAL_SERVER_URL = os.environ.get("LOCAL_SERVER_URL", "http://YOUR_PUBLIC_IP:5000/start-join") 
# MUST MATCH the key in local_server.py
INTERNAL_SECRET_KEY = os.environ.get("INTERNAL_SECRET_KEY", "YourUltraSecureInternalKey123456789") 

@app.route('/join', methods=['GET'])
def forward_join_request():
    # 1. Get the 'tc' parameter from the URL query string
    team_code = request.args.get('tc')

    if not team_code:
        # If tc is missing, return the error the user saw earlier
        return jsonify({"message": "Missing team code 'tc'", "status": "error"}), 400

    print(f"[EXTERNAL] Received public request for team code: {team_code}")

    try:
        # 2. Forward the request securely to the Local Intermediate Server
        headers = {
            'Content-Type': 'application/json',
            'X-Internal-API-Key': INTERNAL_SECRET_KEY 
        }
        payload = {'tc': team_code}
        
        # Use a longer timeout because the bot action takes time
        response = requests.post(LOCAL_SERVER_URL, json=payload, headers=headers, timeout=25)
        
        # 3. Return the response from the local server back to the original client
        return jsonify(response.json()), response.status_code

    except requests.exceptions.RequestException as e:
        # Handles errors like connection timeouts, server down, etc.
        return jsonify({"status": "FAILED", "error": f"Failed to connect to local bot server. Check network/firewall: {e}"}), 503

# Vercel needs a small requirements.txt file:
# Flask
# requests
