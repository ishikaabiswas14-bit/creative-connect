import os
import sys
from pathlib import Path
from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")

BASE_DIR = ROOT_DIR / "dataset_generation"
AI_DIR = BASE_DIR / "ai_model"
FRONTEND_DIR = AI_DIR / "frontend"

sys.path.insert(0, str(AI_DIR))
sys.path.insert(0, str(BASE_DIR))

master = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="/static")
CORS(master)

import api_mysql
import auth_api
import booking_api
import verification_api
import revenue_api
import review_api

sub_apps = [
    api_mysql.app,
    auth_api.app,
    booking_api.app,
    verification_api.app,
    revenue_api.app,
    review_api.app,
]

seen_rules = set()
for sub in sub_apps:
    for rule in sub.url_map.iter_rules():
        if rule.endpoint == "static":
            continue
        methods = tuple(sorted(rule.methods - {"HEAD", "OPTIONS"}))
        key = (rule.rule, methods)
        if key in seen_rules:
            continue
        seen_rules.add(key)
        master.add_url_rule(
            rule.rule,
            endpoint=f"{sub.name}_{rule.endpoint}",
            view_func=sub.view_functions[rule.endpoint],
            methods=list(methods),
        )

@master.route("/")
def serve_index():
    return send_from_directory(str(FRONTEND_DIR), "index.html")

@master.route("/<path:filename>")
def serve_frontend_file(filename):
    target = FRONTEND_DIR / filename
    if target.exists() and target.is_file():
        return send_from_directory(str(FRONTEND_DIR), filename)
    return {"error": "Not found"}, 404

# Alias for gunicorn (Render uses wsgi:app)
app = master

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    master.run(host="0.0.0.0", port=port, debug=True)