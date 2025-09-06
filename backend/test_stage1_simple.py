from src import create_app
from src.database import db

def test_app_creation():
    print("🧪 Testing Stage 1: Database Foundation & Models")
    print("=" * 50)
    
    print("\n1️⃣  Testing Flask App Creation...")
    try:
        app = create_app()
        print("✅ Flask app created successfully")
        print(f"   Database URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print(f"   Secret Key configured: {'SECRET_KEY' in app.config}")
        print(f"   JWT configured: {'JWT_SECRET_KEY' in app.config}")
        return True
    except Exception as e:
        print(f"❌ App creation failed: {e}")
        return False

def test_database_models():
    print("\n2️⃣  Testing Database Models Import...")
    try:
        from src.database import User, College, Course, Review, Comparison, Favorite
        print("✅ All models imported successfully")
        print(f"   Models available: User, College, Course, Review, Comparison, Favorite")
        return True
    except Exception as e:
        print(f"❌ Model import failed: {e}")
        return False

if __name__ == "__main__":
    success1 = test_app_creation()
    success2 = test_database_models()
    
    if success1 and success2:
        print("\n🎉 Stage 1 Basic Tests Passed!")
        print("✅ Ready for database initialization")
        print("\n📋 Next Steps:")
        print("   1. Install requirements: pip install -r requirements.txt")
        print("   2. Run: python init_db.py")
        print("   3. Run: python tmp_rovodev_test_stage1.py")
    else:
        print("\n❌ Stage 1 Tests Failed - Please check the errors above")