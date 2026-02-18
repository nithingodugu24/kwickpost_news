from database import Database
from datetime import datetime, timedelta, time
from flask import render_template, flash, url_for, redirect, session
from werkzeug.utils import secure_filename
import os, re
from config import DEVELOPMENT_MODE, ADMIN_PASSWORD, ADMIN_USERNAME
from telegraph import Telegraph
import pytz
import random

if not DEVELOPMENT_MODE:
    telegraph = Telegraph()
    telegraph.create_account(short_name="short_namekponline2")
db = Database()


def create_directory_if_not_exists(directory):
    try:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Directory '{directory}' created successfully.")
        else:
            print(f"Directory '{directory}' already exists.")
    except:
        pass


create_directory_if_not_exists("tmp")


def getTodaysArticleCount():
    try:
        today_date = datetime.today().date()
        start_of_today = datetime.combine(today_date, time(0, 0))
        timestamp_start_of_today = int(start_of_today.timestamp())
        count = db.article.count_documents({"time": {"$gte": timestamp_start_of_today}})
        return count
    except Exception as err:
        print(f"ERROR getTodaysArticleCount: {err}")
        return 0


def parseArticle(article):
    try:
        formatted_time = datetime.fromtimestamp(
            int(article["time"]), tz=pytz.timezone("Asia/Kolkata")
        ).strftime("%d %b %y, %I:%M %p")
        article["time"] = formatted_time
    except:
        pass
    return article


def time_ago(seconds_ago):
    if seconds_ago < 0:
        return "just now"

    intervals = (
        ("year", 31536000),  # 60 * 60 * 24 * 365
        ("month", 2592000),  # 60 * 60 * 24 * 30
        ("week", 604800),  # 60 * 60 * 24 * 7
        ("day", 86400),  # 60 * 60 * 24
        ("hour", 3600),  # 60 * 60
        ("minute", 60),
        ("second", 1),
    )

    for name, count in intervals:
        value = seconds_ago // count
        if value:
            return f"{value} {name}{'s' if value > 1 else ''} ago"
    return "just now"


def getTodaysViewsCount():
    try:
        now = datetime.now()
        start_of_today = datetime(now.year, now.month, now.day)
        timestamp_start_of_today = int(start_of_today.timestamp())

        pipeline = [
            {"$match": {"time": {"$gte": timestamp_start_of_today}}},
            {
                "$group": {
                    "_id": None,
                    "total_views": {"$sum": {"$ifNull": ["$views", 0]}},
                }
            },
        ]

        result = list(db.article.aggregate(pipeline))
        if result:
            return result[0]["total_views"]
        return 0
    except Exception as err:
        print(f"ERROR getTodaysViewsCount: {err}")
        return 0


def getTotalViewsCount():
    try:
        now = datetime.now()
        start_of_today = datetime(now.year, now.month, now.day)
        timestamp_start_of_today = int(start_of_today.timestamp())

        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_views": {"$sum": {"$ifNull": ["$views", 0]}},
                }
            },
        ]

        result = list(db.article.aggregate(pipeline))
        if result:
            return result[0]["total_views"]
        return 0
    except Exception as err:
        print(f"ERROR getTodaysViewsCount: {err}")
        return 0


def getTopViewPostsdaily(count=5, pageNo=0):
    try:
        now = datetime.now()
        start_of_today = datetime(now.year, now.month, now.day)
        start_of_day = int(start_of_today.timestamp())
        articles = db.article.find(
            {"time": {"$gte": start_of_day, "$lt": int(datetime.now())}}
        ).sort("views", -1)

        return [parseArticle(article) for article in articles]
    except:
        return []


def getTodaysTopViewedArticles(pageNo=0, count=5):
    try:
        now = datetime.now()
        start_of_today = datetime(now.year, now.month, now.day)
        timestamp_start_of_today = int(start_of_today.timestamp())

        pipeline = [
            {"$match": {"time": {"$gte": timestamp_start_of_today}}},
            {"$sort": {"views": -1, "time": -1}},
            {"$skip": pageNo * count},
            {"$limit": count},
        ]

        articles = list(db.article.aggregate(pipeline))
        return [parseArticle(article) for article in articles]

    except Exception as err:
        print(f"ERROR getTodaysTopViewedArticles: {err}")
        return []


def getTopViewPosts(count=5, pageNo=0):
    try:
        articles = (
            db.article.find({}).sort("views", -1).skip(pageNo * count).limit(count)
        )

        return [parseArticle(article) for article in articles]
    except:
        return []


def renderDashboard():
    try:
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        lastestArticles = db.getLatestArticles()
        userlogs = db.userlogs.find({}).sort("time", -1).limit(10)
        userlogs = list(userlogs)

        userlogs = [parseArticle(log) for log in userlogs]

        last_post_time = time_ago(
            int(datetime.now().timestamp()) - lastestArticles[0]["time"]
        )
        lastestArticles = [parseArticle(article) for article in lastestArticles]
        return render_template(
            "admin_dashboard.html",
            todaysPostsCount=getTodaysArticleCount(),
            totalViews=getTotalViewsCount(),
            todayviews=getTodaysViewsCount(),
            latestArticles=lastestArticles,
            lastposttime=last_post_time,
            todaytopposts=getTodaysTopViewedArticles(),
            topposts=getTopViewPosts(),
            userlogs=userlogs,
        )
    except Exception as err:
        return str(err)


def render_deleteArticle(article_id):
    try:
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        db.article.delete_one({"_id": int(article_id)})
        flash("Article deleted successfully")
        return redirect(url_for("dashboard"))
    except Exception as er:
        return str(er)


def render_admin_login(request):
    try:
        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                session["logged_in"] = True
                return redirect(url_for("dashboard"))
            else:
                flash("invalid login !")
                return render_template("admin_login.html")
        return render_template("admin_login.html")
    except Exception as er:
        return str(er)


def render_editArticle(article_id, request):
    try:
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        article = db.getArticle(int(article_id))
        if request.method == "POST":
            title = request.form["title"]
            url = request.form["url"]
            category = request.form["category"]
            summary = request.form["summary"]
            articlebody = request.form["articlebody"]
            keywords = request.form.getlist("keywords[]")

            if "image" in request.files:
                image = request.files["image"]
                if image.filename != "":

                    try:
                        filename = secure_filename(image.filename)
                        image.save(os.path.join("tmp", filename))
                        with open(os.path.join("tmp", filename), "rb") as f:
                            response = telegraph.upload_file(f)

                        image_src = response[0]["src"]

                        url = f"https://telegra.ph{image_src}"
                    except Exception as upload_err:
                        print(f"Telegraph upload failed: {upload_err}")
                        flash("Failed to upload image to Telegraph")
                    finally:
                        try:
                            os.remove(f"tmp/{filename}")
                        except:
                            pass

            if not url:
                url = article["image"]

            updated_article = {
                "title": title,
                "context": summary,
                "postData": articlebody,
                "image": url,
                "keywords": keywords,
                "category": category,
            }

            db.article.update_one({"_id": int(article_id)}, {"$set": updated_article})
            flash("Article updated successfully")
            return redirect(url_for("edit_article", article_id=article_id))
        return render_template("admin_edit_post.html", article=article)

    except Exception as er:
        return str(er)


def render_admin_search(request):
    try:
        articles = []
        query = ""
        if request.method == "POST":
            query = request.form["query"]
            pageno = 0
            try:
                pageno = int(request.form["pageno"])
            except:
                pass
            regex = re.compile(query, re.IGNORECASE)
            search_filter = {
                "$or": [{"postData": {"$regex": regex}}, {"title": {"$regex": regex}}]
            }
            articles = (
                db.article.find(search_filter)
                .sort("time", -1)
                .skip(pageno * 10)
                .limit(10)
            )
            articles = list(articles)
            articles = [parseArticle(article) for article in articles]

        else:
            lastestArticles = db.getLatestArticles()
            articles = [parseArticle(article) for article in lastestArticles]
        return render_template("admin_search.html", articles=articles, query=query)
    except Exception as er:
        return str(er)


def render_post_article(request):
    try:
        rand = random.randint(100000, 9999999999)
        if request.method == "POST":
            title = request.form["title"]
            url = request.form["url"]
            category = request.form["category"]
            summary = request.form["summary"]
            source = request.form["source"]
            sourceId = request.form["sourceId"]
            articlebody = request.form["articlebody"]
            keywords = request.form.getlist("keywords[]")
            if "image" in request.files:
                image = request.files["image"]
                if image.filename != "":

                    try:
                        filename = secure_filename(image.filename)
                        image.save(os.path.join("tmp", filename))
                        with open(os.path.join("tmp", filename), "rb") as f:
                            response = telegraph.upload_file(f)

                        image_src = response[0]["src"]

                        url = f"https://telegra.ph{image_src}"
                    except Exception as upload_err:
                        print(f"Telegraph upload failed: {upload_err}")
                        flash("Failed to upload image to Telegraph")
                    finally:
                        try:
                            os.remove(f"tmp/{filename}")
                        except:
                            pass

            suc = db.createArticle(
                title=title,
                context=summary,
                imageUrl=url,
                postData=articlebody,
                keywords=keywords,
                category=category,
                source=source,
                sourceId=sourceId,
            )
            if suc:
                flash("Article Posted")
                return redirect(url_for("dashboard"))
            else:
                flash("Error while posting")

        return render_template("admni_post.html", random=rand)
    except Exception as er:
        return str(er)
