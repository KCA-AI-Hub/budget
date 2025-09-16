#!/usr/bin/env python3
"""
Simple backend runner from within the backend directory.
"""

import sys
import os
from pathlib import Path

# Add the src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Set Flask environment variables
os.environ.setdefault('FLASK_ENV', 'development')
os.environ.setdefault('FLASK_DEBUG', 'True')
os.environ.setdefault('FLASK_PORT', '5000')
os.environ.setdefault('FLASK_HOST', '127.0.0.1')

if __name__ == "__main__":
    try:
        from app import create_app

        app = create_app()

        debug_mode = os.getenv("FLASK_DEBUG", "True").lower() == "true"
        port = int(os.getenv("FLASK_PORT", "5000"))
        host = os.getenv("FLASK_HOST", "127.0.0.1")

        print("Budget Management System Backend")
        print(f"Server: http://{host}:{port}")
        print(f"Mode: {os.getenv('FLASK_ENV', 'development')}")

        app.run(debug=debug_mode, port=port, host=host)

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)