import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.environ.get("MONGODB_URL")
DATABASE_NAME = os.environ.get("DATABASE_NAME", "newsWebsite")
ARTICLE_COLLECTION_NAME = "articles"
SETTINGS_COLLECTION_NAME = "settings"
COUTER_COLLECTION_NAME = "articleCouter"
TRENDING_COLLECTION_NAME = "trendingArticles"
USER_LOGS_COLLECTION_NAME = "userLogs"
INSTAGRAM_COLLECTION_NAME = "instagramPosts"
INSTAGRAM_UPLOADED_COLLECTION_NAME = "instagramUploaded"

COLOR_CODE = "#b83945"
SESSION_KEY = os.environ.get("SESSION_KEY", "default_secret_key")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "password")
DEVELOPMENT_MODE = os.environ.get("DEVELOPMENT_MODE", "False").lower() == "true"

INSTAGRAM_ID = os.environ.get("INSTAGRAM_ID")
INSTAGRAM_ACCESS_TOKEN = os.environ.get("INSTAGRAM_ACCESS_TOKEN")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
