#!/usr/bin/env python3

import sys
import os

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, will use system env vars

# Add the backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src', 'backend'))

from app import create_app

if __name__ == '__main__':
    app = create_app()
    print('[*] Starting Health Lens Flask app...')
    print('[*] Access your app at: http://localhost:5001')
    print('[*] Your Ibuprofen should now show both doses without time restrictions!')
    print('[*] Changes applied:')
    print('   - Fixed multiple doses display (2 doses for Ibuprofen)')
    print('   - Removed time window restrictions')
    print('   - "Take Now" works at any time')
    print()
    app.run(host='0.0.0.0', port=5001, debug=True)