from __future__ import annotations

import os
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
SRC_DIR = APP_DIR / "src"
sys.path.insert(0, str(SRC_DIR))

from server import create_app
from waitress import serve


def main() -> None:
  port = int(os.environ.get("PORT", 5000))
  threads = int(os.environ.get("THREADS", 8))

  app = create_app()
  print(f"Starting SynthPAI Production Server on http://0.0.0.0:{port} ({threads} worker threads)")
  print("Ready for ngrok and team annotation.")

  serve(app, host="0.0.0.0", port=port, threads=threads)


if __name__ == "__main__":
  main()
