#!/usr/bin/env python3
"""
Budget Management System Backend Runner

This script properly sets up the Python path and runs the Flask application
to avoid import issues with relative imports.
"""

import sys
import os
from pathlib import Path

# Add the backend/src directory to Python path
backend_src = Path(__file__).parent / "backend" / "src"
sys.path.insert(0, str(backend_src))

# Set Flask environment variables
os.environ.setdefault('FLASK_ENV', 'development')
os.environ.setdefault('FLASK_DEBUG', 'True')
os.environ.setdefault('FLASK_PORT', '5000')
os.environ.setdefault('FLASK_HOST', '127.0.0.1')

if __name__ == "__main__":
    try:
        # Import and create the Flask app
        from app import create_app

        app = create_app()

        # Get configuration from environment
        debug_mode = os.getenv("FLASK_DEBUG", "True").lower() == "true"
        port = int(os.getenv("FLASK_PORT", "5000"))
        host = os.getenv("FLASK_HOST", "127.0.0.1")

        print(f"🚀 Starting Budget Management System Backend")
        print(f"📍 Server: http://{host}:{port}")
        print(f"🔧 Environment: {os.getenv('FLASK_ENV', 'development')}")
        print(f"🐛 Debug Mode: {debug_mode}")
        print(f"📋 Health Check: http://{host}:{port}/api/health")
        print("=" * 50)

        app.run(debug=debug_mode, port=port, host=host)

    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("📝 Make sure all required dependencies are installed:")
        print("   pip install flask flask-sqlalchemy flask-wtf python-dotenv pandas numpy scikit-learn")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        sys.exit(1)