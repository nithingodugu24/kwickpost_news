from flask import Flask
from threading import Thread
import time
import os
import logging
import gc
import psutil
from web.routes import app  # Ensure this is correctly imported
from config import DEVELOPMENT_MODE
from utils.uploadArticles import upload, instagram
from utils.updateTrending import update
from database import Database
import sys

db = Database()
port = int(os.environ.get("PORT", 5000))
RESTART_INTERVAL = 60 * 60 * 5  # 5 hours in seconds


def clear_cache():
    while True:
        try:
            logging.info("Clearing cache...")
            gc.collect()
            process = psutil.Process(os.getpid())
            process.memory_full_info()
            process.memory_info().rss  # Clear Resident Set Size memory
            logging.info("Cache cleared")
        except Exception as e:
            logging.error(f"Error in clear_cache: {e}")

        time.sleep(60 * 10)  # Clear cache every 10 minutes


def fetch_articles():
    while True:
        try:
            logging.info("Fetching latest articles...")
            upload()
            logging.info("Completed fetching latest articles")
            logging.info("Getting Instagram updates...")
            instagram()
            logging.info("Updating trending articles...")
            update()
            logging.info("Completed updating trending articles")
            db.deleteOldUserLogs(100)
        except Exception as e:
            logging.error(f"Error in fetch_articles: {e}")

        time.sleep(60 * 7)  # Fetch every 7 minutes


def schedule_restart():
    logging.info("Application will restart every 5 hours.")
    time.sleep(RESTART_INTERVAL)
    logging.info("Restarting application...")
    sys.exit()  # Exit the process, triggering a restart by Koyeb


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    fetch_thread = Thread(target=fetch_articles)
    fetch_thread.daemon = True
    fetch_thread.start()

    # Uncomment to start cache clearing if needed
    # if not DEVELOPMENT_MODE:
    #     cache_thread = Thread(target=clear_cache)
    #     cache_thread.daemon = True
    #     cache_thread.start()

    restart_thread = Thread(target=schedule_restart)
    restart_thread.daemon = True
    restart_thread.start()

    app.run(debug=DEVELOPMENT_MODE, host="0.0.0.0", port=port)
