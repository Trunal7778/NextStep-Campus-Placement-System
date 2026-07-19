import sys
import os

# Add the placement_system directory to the Python path at the beginning
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'placement_system'))

from app import create_app

# Create the Flask application instance
app = create_app()
