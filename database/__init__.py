from pymongo import MongoClient
from config import *
import re
from threading import Lock
from datetime import datetime


class Database(object):
    _instance = None
    _lock = Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(Database, cls).__new__(cls)
                try:
                    pass
                except Exception as e:
                    print(f"Failed to connect to MongoDB: {e}")
                    cls._instance = None
        return cls._instance

    def __init__(self):
        if hasattr(self, 'client'):
            return

        if not MONGODB_URL:
            print("WARNING: MONGODB_URL not found in environment variables. Database features will fail.")
            self.client = None
            self.db = None
            return

        try:
            self.client = MongoClient(MONGODB_URL)
            self.db = self.client[DATABASE_NAME]
            self.article = self.db[ARTICLE_COLLECTION_NAME]
            self.settings = self.db[SETTINGS_COLLECTION_NAME]
            self.counter = self.db[COUTER_COLLECTION_NAME]
            self.trending = self.db[TRENDING_COLLECTION_NAME]
            self.userlogs = self.db[USER_LOGS_COLLECTION_NAME]
            self.instagram = self.db[INSTAGRAM_COLLECTION_NAME]
            self.instagram_UPLOADED = self.db[INSTAGRAM_UPLOADED_COLLECTION_NAME]
            print(f"Connected to MongoDB: {DATABASE_NAME}")
        except Exception as e:
            print(f"Failed to initialize Database: {e}")
            self.client = None

    def initialize_counter(self):
        if self.counter.find_one({"_id": "1"}) is None:
            self.counter.insert_one({"_id": "1", "sequence_value": 0})

    def getArticleId(self):
        try:
            sequence_document = self.counter.find_one_and_update(
                filter={"_id": "1"},
                update={"$inc": {"sequence_value": 1}},
                return_document=True,
            )

            if sequence_document is None:
                raise ValueError("Counter document not found")

            return sequence_document["sequence_value"]
        except Exception as err:
            print(f"ERROR getArticleId: {err}")

    def insert_instagram_post(self, text, caption, hashtags, image, priority):
        try:
            if not all((text, caption, hashtags, image)):
                return False
            self.instagram.insert_one(
                document={
                    "text": text,
                    "caption": caption,
                    "hashtags": hashtags,
                    "image": image,
                    "priority": priority,
                }
            )
            return True

        except:
            pass

    def insert_instagram_uploaded(
        self,
        text,
        caption,
    ):
        try:
            if not all(
                (
                    text,
                    caption,
                )
            ):
                return False
            self.instagram_UPLOADED.insert_one(
                document={"text": text, "caption": caption}
            )
            return True

        except:
            pass

    def createArticle(
        self,
        title,
        context,
        imageUrl,
        postData,
        keywords=None,
        category=None,
        sourceId=None,
        source=None,
    ):
        try:
            if self.article is None:
                return False
            if not all((title, context, postData)):
                return False
            if self.articleExists(sourceId, source):
                return
            time = int(datetime.now().timestamp())
            articleId = self.getArticleId()
            self.article.insert_one(
                document={
                    "_id": articleId,
                    "time": time,
                    "title": title,
                    "category": category,
                    "keywords": keywords,
                    "image": imageUrl,
                    "context": context,
                    "postData": postData,
                    "sourceId": sourceId,
                    "source": source,
                }
            )
            return True

        except Exception as err:
            print(f"ERROR createArticle: {err}")
            return False

    def getArticle(self, id):
        try:
            if not id:
                return False
            article = self.article.find_one(filter={"_id": id})
            return article
        except Exception as err:
            print(f"ERROR getArticle: {err}")
            return False

    def articleExists(self, sourceId, source):
        try:
            article = self.article.find_one(
                filter={"sourceId": sourceId, "source": source}
            )
            if article:
                return True
        except Exception as err:
            print(f"ERROR articleExists: {err}")
        return False

    def getLatestArticles(self, count=10, fields=None, pageNo=0):
        try:
            if self.article is None:
                return []
            projection = fields if fields else {}
            articles = (
                self.article.find({}, projection)
                .sort("time", -1)
                .skip(pageNo * count)
                .limit(count)
            )
            return list(articles)
        except Exception as err:
            print(f"ERROR getLatestArticles: {err}")
            return []

    def get_instagram(self, limit=10):
        try:
            if self.instagram is None:
                return []
            projection = {}
            articles = self.instagram.find({}, projection).sort("time", -1).limit(limit)
            return list(articles)
        except:
            pass

    def get_instagram_uploaded(self, limit=10):
        try:
            if self.instagram_UPLOADED is None:
                return []
            projection = {}
            articles = (
                self.instagram_UPLOADED.find({}, projection)
                .sort("time", -1)
                .limit(limit)
            )
            return list(articles)
        except:
            pass

    def getCategoryArticles(self, category, count=10):
        try:
            regex = re.compile(category, flags=re.IGNORECASE)
            articles = (
                self.article.find({"category": {"$regex": regex}})
                .sort("time", -1)
                .limit(count)
            )
            return list(articles)
        except Exception as err:
            print(f"ERROR getCategoryArticles: {err}")
            return []

    def deleteOldUserLogs(self, max_records=100):
        try:
            if self.userlogs is None:
                return
            current_count = self.userlogs.count_documents({})
            if current_count <= max_records:
                return

            excess_count = current_count - max_records
            oldest_logs = self.userlogs.find().sort("time", 1).limit(excess_count)
            ids_to_delete = [log["_id"] for log in oldest_logs]

            if ids_to_delete:
                result = self.userlogs.delete_many({"_id": {"$in": ids_to_delete}})
                print(f"Deleted {result.deleted_count} old user log(s)")
        except Exception as err:
            print(f"ERROR deleteOldUserLogs: {err}")


# Usage example:
# db = Database()
# collection = db.get_collection('test_collection')
# db.insert_one('test_collection', {"name": "John Doe"})
# db.find_one('test_collection', {"name": "John Doe"})
# db.update_one('test_collection', {"name": "John Doe"}, {"$set": {"name": "
