#!/usr/bin/env python3
""" Simple shim app to perform simple authorization of an LLM service """
import os
import requests
from flask import Flask, request, Response, jsonify
import dotenv

# Load Environment Variables
dotenv.load_dotenv()
# Where your LLM Studio API is running
API_URL = os.getenv("API_URL","http://llm.myapi.home:1234/v1")
AUTHORIZED_KEYS = os.getenv(
    "AUTHORIZATION_KEYS", 
    "your-authorized-key,not-needed").split(',')
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "t")

def validate_key(key):
    """Validate Keys"""
    api_key_found = key in AUTHORIZED_KEYS
    print(f"Valid number of authorized keys: {len(AUTHORIZED_KEYS)}")
    print(f"API Key valid: {api_key_found}")
    return api_key_found 


app = Flask(__name__)

# Expected OpenAI API key (Bearer token)
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "test-key")

@app.before_request
def check_auth():
    """Verify Bearer token before handling any request."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401

    token = auth_header.split(" ", 1)[1].strip()
    if not validate_key(token):
        return jsonify({"error": "Invalid API key"}), 403


@app.route("/v1/<path:endpoint>", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
def proxy(endpoint):
    """Proxy OpenAI-compatible requests to LLM Studio."""
    target_url = f"{API_URL}/{endpoint}"

    # Pass everything except Authorization header
    headers = {k: v for k, v in request.headers if k.lower() != "authorization"}

    resp = requests.request(
        method=request.method,
        url=target_url,
        headers=headers,
        params=request.args,
        data=request.get_data(),
        cookies=request.cookies,
        allow_redirects=False,
    )

    # Build the response
    excluded_headers = ["content-encoding", "content-length", "transfer-encoding", "connection"]
    response_headers = [(name, value) for (name, value) in resp.raw.headers.items()
                        if name.lower() not in excluded_headers]

    return Response(resp.content, resp.status_code, response_headers)


if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=DEBUG)