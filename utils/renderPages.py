from flask import render_template, redirect, Response, send_file
from database import Database
import re
import logging
from datetime import datetime
import pytz
import requests
from io import BytesIO
from PIL import Image
from config import DEVELOPMENT_MODE

db = Database()


WEBSITE_ROOT = "https://www.kwickpost.online"


def genUrl(title, id, category):
    try:
        pattern = r"[^A-Za-z0-9\s]"
        title = re.sub(pattern, "", title)
        title = re.sub(r"\s+", " ", title).strip().lower()
        url = f"{WEBSITE_ROOT}/{category}/{title.replace(' ', '-')}-{id}.html".lower()
        return url
    except Exception as e:
        logging.error(f"Error generating URL: {e}")
        return f"{id}-{title}"


def parse_time(article):
    try:
        newsUpdatedTime = article["time"]
        formatted_time = datetime.fromtimestamp(
            int(newsUpdatedTime), tz=pytz.timezone("Asia/Kolkata")
        ).strftime("%d %b %Y, %I:%M %p %Z")
        article["time"] = formatted_time
        article["url"] = genUrl(
            title=article["title"], id=article["_id"], category=article["category"]
        )
        article["url"] = article["url"].lower()
        article["image"] = f"/images/{article['_id']}.jpg?height=100"
        return article
    except Exception as e:
        logging.error(f"Error parsing time: {e}")
        return article


def renderCategory(category):
    try:
        articles = db.getCategoryArticles(category=category)
        latestArticles = [parse_time(article) for article in articles]
        return render_template(
            "category.html", category=category.capitalize(), articles=latestArticles
        )
    except Exception as e:
        logging.error(f"Error rendering category: {e}")
        return str("Something Went wrong")


def is_bot(user_agent):
    bot_indicators = [
        "bot",
        "crawl",
        "slurp",
        "spider",
        "mediapartners",
        "googlebot",
        "googleother",
        "bingbot",
        "yandexbot",
        "baiduspider",
        "duckduckbot",
        "facebot",
        "ia_archiver",
        "applebot",
        "yahoo",
        "pinterest",
    ]
    user_agent = user_agent.lower()
    return any(bot in user_agent for bot in bot_indicators)


def get_public_ip(request):
    ip = ""
    try:
        if request.headers.getlist("X-Forwarded-For"):
            ip = request.headers.getlist("X-Forwarded-For")[0]
        else:
            ip = request.remote_addr
    except:
        pass
    return ip


def render_search_page(query):
    try:
        if query:
            regex = re.compile(query, re.IGNORECASE)
            search_filter = {
                "$or": [{"postData": {"$regex": regex}}, {"title": {"$regex": regex}}]
            }
            articles = db.article.find(search_filter).sort("time", -1).limit(10)
            articles = list(articles)
            articles = [parse_time(article) for article in articles]
            return render_template("search.html", articles=articles, query=query)
        else:
            articles = db.getLatestArticles()
            articles = list(articles)
            articles = [parse_time(article) for article in articles]
            return render_template("search.html", articles=articles)
    except Exception as e:
        return str(e)


def renderNewsPage(pageName, request):
    try:
        if "-" in pageName:
            try:
                articleId = pageName.split(".html")[0].split("-")[-1]
                articleId = re.search(r"[0-9]+", articleId)
                articleId = articleId.group()
                articleId = int(articleId)
                if not articleId:
                    raise Exception("ARTICLE ID NOT FOUND")
            except Exception:
                return redirect("/")

            articleData = db.getArticle(articleId)
            if not articleData:
                return "Article not found"

            try:
                # Detect if the visitor is a bot

                user_agent = request.headers.get("User-Agent", "")

                try:
                    if (
                        not is_bot(user_agent)
                        and not "bot" in str(user_agent).lower()
                        and not "google" in str(user_agent).lower()
                    ):
                        db.userlogs.insert_one(
                            {
                                "ip": get_public_ip(request),
                                "time": int(datetime.now().timestamp()),
                                "useragent": user_agent,
                                "page": request.url,
                            }
                        )
                except Exception as err:
                    pass

                if (
                    not DEVELOPMENT_MODE
                    and not is_bot(user_agent)
                    and not "bot" in str(user_agent).lower()
                    and not "google" in str(user_agent).lower()
                ):
                    # Increase the view count
                    db.article.update_one({"_id": articleId}, {"$inc": {"views": 1}})
            except:
                pass

            newsHeadline = articleData.get("title", "")
            newsUpdatedTime = datetime.fromtimestamp(
                int(articleData.get("time", 0)), tz=pytz.timezone("Asia/Kolkata")
            ).strftime("%d %b %Y, %I:%M %p %Z")
            articleTime = (
                datetime.fromtimestamp(
                    int(articleData.get("time", 0)), tz=pytz.timezone("Asia/Kolkata")
                ).strftime("%Y-%m-%dT%H:%M:%S%z")[:-2]
                + ":"
                + datetime.fromtimestamp(
                    int(articleData.get("time", 0)), tz=pytz.timezone("Asia/Kolkata")
                ).strftime("%Y-%m-%dT%H:%M:%S%z")[-2:]
            )
            newsSubject = articleData.get("context", "")
            newsImage = articleData.get("image", "")
            newsImage = f"/images/{articleId}.jpg?height=500"
            newsData = articleData.get("postData", "")
            category = articleData.get("category", "")
            titleShort = newsHeadline[:30]
            keywords = ""
            for kwd in articleData.get("keywords", []):
                keywords += f"{kwd},"
            keywords += "kwickpost news, kwickpost.online, kwick post"
            clean_text = re.sub(r"<[^>]*>", "", newsData)
            schemaArticleBody = re.sub(r"[^a-zA-Z0-9\s]+", " ", clean_text)
            titleurl = re.sub(r"[^A-Za-z0-9\s]", "", newsHeadline)
            titleurl = re.sub(r"\s+", " ", titleurl).strip().lower()
            pageUrl = genUrl(title=newsHeadline, category=category, id=articleId)

            latestarticles = db.getLatestArticles(count=4)
            latest3 = []
            for article in latestarticles:
                article["url"] = genUrl(
                    title=article["title"],
                    category=article["category"],
                    id=article["_id"],
                )
                if str(article["_id"]) != str(articleId):
                    latest3.append(article)
            if len(latest3) == 4:
                latest3.pop()

            return render_template(
                "newsPage.html",
                newsHeadline=newsHeadline,
                newsUpdatedTime=newsUpdatedTime,
                newsSubject=newsSubject,
                newsImage=newsImage,
                newsData=newsData,
                category=category,
                titleShort=titleShort,
                latest3=latest3,
                articleTime=articleTime,
                keywords=keywords,
                schemaArticleBody=schemaArticleBody,
                pageUrl=pageUrl,
                storyId=article["_id"],
            )
        else:
            return redirect("/")
    except Exception as e:
        logging.error(f"Error rendering news page: {e}")
        return str("Something Went wrong")


def renderIndex():
    try:
        top3 = db.trending.find_one({"_id": 1})
        t1 = db.getArticle(top3["t1"])
        t2 = db.getArticle(top3["t2"])
        t3 = db.getArticle(top3["t3"])

        t1Url = genUrl(t1["title"], t1["_id"], t1["category"])
        t2Url = genUrl(t2["title"], t2["_id"], t2["category"])
        t3Url = genUrl(t3["title"], t3["_id"], t3["category"])

        latestArticles = db.getLatestArticles(
            fields={
                "_id": 1,
                "title": 1,
                "image": 1,
                "time": 1,
                "category": 1,
                "context": 1,
            }
        )
        latestArticles = [parse_time(article) for article in latestArticles]

        return render_template(
            "index.html",
            t1Url=t1Url,
            t1Title=t1["title"],
            t1Image=f"/images/{t1['_id']}.jpg?height=500",
            t2Url=t2Url,
            t2Image=f"/images/{t2['_id']}.jpg?height=300",
            t2Title=t2["title"],
            t3Url=t3Url,
            t3Image=f"/images/{t3['_id']}.jpg?height=300",
            t3Title=t3["title"],
            articles=latestArticles,
        )
    except Exception as e:
        logging.error(f"Error rendering index: {e}")
        return str("Something Went wrong")


def latestnewspages(pageno):
    try:
        articles = db.getLatestArticles(count=10, pageNo=pageno)
        articles = [parse_time(article) for article in articles]
        return render_template("latestNewsPages.html", articles=articles)
    except Exception as e:
        logging.error(f"Error rendering latest news pages: {e}")
        return str(e)


def renderLatestFeedxml():
    try:
        articles = db.getLatestArticles(count=200)  # Adjust count as needed
        if not articles:
            return "No articles found"

        xml_articles = []
        for article in articles:
            url = genUrl(
                title=article["title"], category=article["category"], id=article["_id"]
            )
            lastmod = (
                datetime.fromtimestamp(
                    int(article["time"]), tz=pytz.timezone("Asia/Kolkata")
                ).strftime("%Y-%m-%dT%H:%M:%S%z")[:-2]
                + ":"
                + datetime.fromtimestamp(
                    int(article["time"]), tz=pytz.timezone("Asia/Kolkata")
                ).strftime("%Y-%m-%dT%H:%M:%S%z")[-2:]
            )

            xml_articles.append({"url": url, "lastmod": lastmod})

        xml_sitemap = render_template("sitemap_template.xml", articles=xml_articles)
        response = Response(xml_sitemap, mimetype="application/xml")
        return response

    except Exception as e:
        logging.error(f"Error rendering latest news pages: {e}")
        return str(e)


def renderNewsSitemap():
    try:
        articles = db.getLatestArticles(count=400)
        xml_articles = []
        for article in articles:
            title = article["title"]
            utitle = re.sub(r"[^A-Za-z0-9\s]", "", title)
            utitle = re.sub(r"\s+", " ", utitle).strip().lower()
            url = genUrl(title=title, category=article["category"], id=article["_id"])
            publication_date = (
                datetime.fromtimestamp(
                    int(article["time"]), tz=pytz.timezone("Asia/Kolkata")
                ).strftime("%Y-%m-%dT%H:%M:%S%z")[:-2]
                + ":"
                + datetime.fromtimestamp(
                    int(article["time"]), tz=pytz.timezone("Asia/Kolkata")
                ).strftime("%Y-%m-%dT%H:%M:%S%z")[-2:]
            )
            keywords = (
                ",".join(article["keywords"])
                + ",kwickpost,kwickpost news,kwickpost.online"
            )
            xml_articles.append(
                {
                    "url": url,
                    "publication_date": publication_date,
                    "title": title,
                    "keywords": keywords,
                }
            )
        xml_sitemap = render_template("news-sitemap.xml", articles=xml_articles)
        response = Response(xml_sitemap, mimetype="application/xml")
        return response
    except Exception as e:
        logging.error(f"Error rendering latest news pages: {e}")
        return "Something went wrong"


def renderImage(pid, height=500):
    try:
        pid = re.search(r"[0-9]+", pid)
        pid = pid.group()
        articleData = db.getArticle(
            int(pid)
        )  # Assuming db.getArticle(pid) fetches article data
        url = articleData[
            "image"
        ]  # Assuming 'image' is the key for image URL in article data
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

        resp = requests.get(url, headers=headers)
        if resp.content:
            # Determine MIME type from response headers
            mimetype = resp.headers["Content-Type"]
            mime = "jpeg"
            if "png" in mimetype:
                mime = "png"
            elif "webp" in mimetype:
                mime = "webp"

            bytesio = BytesIO(resp.content)
            image = Image.open(bytesio)

            # Calculate new width to maintain aspect ratio
            aspect_ratio = image.width / image.height
            width = int(height * aspect_ratio)

            # Resize image
            image = image.resize((width, height), Image.LANCZOS)

            # Save image to output with optimization

            output = BytesIO()
            image.save(output, format=mime.upper(), quality=85, optimize=True)
            output.seek(0)
            filename = url.split("/")[-1]
            return send_file(output, download_name=filename, mimetype=mimetype)

        else:
            return "Failed to fetch image from URL"

    except Exception as e:
        return str(e)
