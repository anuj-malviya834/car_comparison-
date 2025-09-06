#!/usr/bin/env python3
"""
Development server runner for testing APIs
"""

from src import create_app
from src.database import db

def run_development_server():
    app = create_app()
    
    with app.app_context():
        db.create_all()
        print("🚀 Development server starting...")
        print("📡 API Endpoints available:")
        print("   POST /api/auth/register")
        print("   POST /api/auth/login")
        print("   POST /api/auth/refresh")
        print("   GET  /api/auth/profile")
        print("   PUT  /api/auth/profile")
        print("   POST /api/auth/change-password")
        print("\n🧪 Test with:")
        print("   python tmp_rovodev_test_stage2.py")
        print("   Or use Postman/Thunder Client")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == "__main__":
    run_development_server()