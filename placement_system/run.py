


"""
Application Entry Point
Run this file to start the Flask development server
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from app import create_app

# Create Flask application
app = create_app()

if __name__ == '__main__':
    # Get configuration from environment
    debug_mode = os.environ.get('FLASK_ENV', 'development') == 'development'
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    port = int(os.environ.get('FLASK_PORT', 5000))
    
    print("=" * 60)
    print(f"[START] Starting College Placement Management System")
    print(f"[ENV] Environment: {os.environ.get('FLASK_ENV', 'development')}")
    print(f"[URL] Server: http://{host}:{port}")
    print("=" * 60)
    print("\n[CREDS] Default Credentials:")
    print(f"   Admin:   {os.environ.get('ADMIN_EMAIL', 'admin1@university.edu')} / {os.environ.get('ADMIN_PASSWORD', 'Admin@123')}")
    print("=" * 60)
    print("\n[INFO] Press CTRL+C to stop the server\n")
    
    # Run the application
    app.run(
        host=host,
        port=port,
        debug=debug_mode
    )
