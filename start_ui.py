"""
Start the V75 Trading Bot Web UI
"""
import os
import sys
import webbrowser
from threading import Timer

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from ui.app import app, socketio

def open_browser():
    """Open browser after a short delay"""
    webbrowser.open('http://localhost:5000')

if __name__ == '__main__':
    print("=" * 60)
    print("V75 Trading Bot - Web Dashboard")
    print("=" * 60)
    print("\n✓ Starting web server...")
    print("✓ Dashboard URL: http://localhost:5000")
    print("\n✓ Opening browser in 2 seconds...")
    print("\nPress Ctrl+C to stop the server\n")
    print("=" * 60)
    
    # Open browser after 2 seconds
    Timer(2, open_browser).start()
    
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("Shutting down server...")
        print("Goodbye!")
        print("=" * 60)
