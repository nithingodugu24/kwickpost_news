import os
from dotenv import load_dotenv

def check_env():
    load_dotenv()
    required = [
        "MONGODB_URL",
        "OPENAI_API_KEY",
        "INSTAGRAM_ID",
        "INSTAGRAM_ACCESS_TOKEN",
        "ADMIN_USERNAME",
        "ADMIN_PASSWORD"
    ]
    
    missing = []
    print("Checking environment variables...")
    for key in required:
        val = os.environ.get(key)
        if not val:
            missing.append(key)
        else:
            print(f"[OK] {key} is set.")
            
    if missing:
        print("\n[WARNING] The following variables are missing:")
        for key in missing:
            print(f" - {key}")
        print("\nPlease update your .env file.")
    else:
        print("\n[SUCCESS] All required environment variables are set!")

if __name__ == "__main__":
    check_env()
