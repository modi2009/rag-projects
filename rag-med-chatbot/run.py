# run.py
from backend.app.api import create_app
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent  # project root
FRONTEND_DIR = BASE_DIR / "frontend"
app = create_app(FRONTEND_DIR)


if __name__ == "__main__":
# for local development only
    app.run(host="0.0.0.0", port=5000, debug=True)