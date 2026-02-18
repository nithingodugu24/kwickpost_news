import requests
import json
from bson.objectid import ObjectId
from bs4 import BeautifulSoup
from utils.articleData import genContent
from utils.askAi import askAlreadyExists, can_post_instagram, instagram_filter_approve
from database import Database

from utils.imageApi import searchImages, storeImage
from utils.instagram_upload import create_news_image, upload_to_instagram_api
from datetime import datetime
import pytz

ist = pytz.timezone("Asia/Kolkata")
current_time = datetime.now(ist)

# --------Database Initialization ---------
db = Database()
# --------End of Database Initialization ---------


# ---------Articles api-----------------
def exploreIndTodLatest():
    try:
        url = "https://www.indiatoday.in/"
        resp = requests.get(url)
        if resp and resp.text and '"@type": "ItemList"' in resp.text:
            soup = BeautifulSoup(resp.text, "lxml")
            elements = soup.find_all("script", type="application/ld+json")
            for element in elements:
                try:
                    jsData = json.loads(element.string)
                except:
                    continue
                if jsData["@type"] == "ItemList":
                    latestList = jsData["itemListElement"][0]
                    articlesList = []
                    for listItem in latestList:
                        articleDict = {}
                        articleDict["source"] = "INDTOD"
                        articleDict["sourceId"] = listItem["url"].split("-")[-4]
                        articleDict["url"] = listItem["url"]
                        articlesList.append(articleDict)
                    return articlesList

        else:
            print("Failed to retrieve the page")
            return []
    except Exception as e:
        print("An error occurred:", e)
        return []


def exploreMintLatest():
    try:
        url = "https://www.livemint.com/latest-news"
        resp = requests.get(url)
        if resp and resp.text and '"@type": "ItemList"' in resp.text:
            soup = BeautifulSoup(resp.text, "lxml")
            elements = soup.find_all("script", type="application/ld+json")
            for element in elements:
                try:
                    jsData = json.loads(element.string)
                except:
                    continue
                if jsData["@type"] == "ItemList":
                    latestList = jsData["itemListElement"]
                    articlesList = []
                    for listItem in latestList:
                        articleDict = {}
                        articleDict["source"] = "MINT"
                        articleDict["sourceId"] = (
                            listItem["url"].split("-")[-1].replace(".html", "")
                        )
                        articleDict["url"] = listItem["url"]
                        articlesList.append(articleDict)
                    return articlesList

        else:
            print("Failed to retrieve the page")
            return []
    except Exception as e:
        print("An error occurred:", e)
        return []


def exploreIndExpLatest():
    try:
        url = "https://indianexpress.com/latest-news/"
        resp = requests.get(url)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            articleClasses = soup.find_all("div", class_="articles")
            articles = []
            for article in articleClasses:
                article_dict = {}
                link = article.find("a", href=True)
                if link:
                    article_dict["source"] = "INDEXP"
                    article_dict["sourceId"] = (
                        link["href"].split("-")[-1].replace("/", "")
                    )
                    article_dict["url"] = link["href"]

                # title = article.find('h2')
                # if title:
                #     article_dict['title'] = title.text.strip()
                articles.append(article_dict)
            return articles
        else:
            print("Failed to retrieve the page")
            return []
    except Exception as e:
        print("An error occurred:", e)
        return []


def exploreHindTimLatest():
    try:
        url = "https://www.hindustantimes.com/latest-news"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        }

        resp = requests.get(url, headers=headers)

        if (
            resp
            and resp.text
            and "https://schema.org/ItemListOrderAscending" in resp.text
        ):
            soup = BeautifulSoup(resp.text, "lxml")
            elements = soup.find_all("script", type="application/ld+json")
            for element in elements:
                try:
                    jsData = json.loads(element.string)
                except:
                    continue

                if jsData["@type"] == "ItemList":
                    latestList = jsData["itemListElement"]
                    articlesList = []
                    for listItem in latestList:
                        articleDict = {}
                        articleDict["source"] = "HINDTIME"
                        articleDict["sourceId"] = (
                            listItem["url"].split("-")[-1].replace(".html", "")
                        )
                        articleDict["url"] = listItem["url"]
                        articlesList.append(articleDict)
                    return articlesList

        else:
            print("Failed to retrieve the page")
            return []
    except Exception as e:
        print("An error occurred:", e)
        return []


# ---------End of Articles api-----------------


# ---------Article Content api-----------------
def getArticleContent(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        }
        resp = requests.get(url, headers=headers)

        if resp and resp.text and "articleBody" in resp.text:
            soup = BeautifulSoup(resp.text, "lxml")
            json_scripts = soup.find_all("script", type="application/ld+json")
            for idx, script in enumerate(json_scripts, start=1):

                try:
                    json_data = json.loads(script.string)
                    if json_data.get("@type", False) == "NewsArticle":
                        if not "/opinion/" in json_data.get("url", False):
                            return json_data["headline"]
                except json.JSONDecodeError as e:
                    # pass
                    print(f"Error decoding JSON in {url} script ={idx}: {e}")

    except:
        pass


# ---------End of Article Content api-----------------


def fetchLatest():
    articlesList = []
    try:
        try:
            indiaTodayList = exploreIndTodLatest()
            if len(indiaTodayList) > 0:
                articlesList.extend(indiaTodayList)
        except:
            pass

        try:
            indiaExpressList = exploreIndExpLatest()
            if len(indiaExpressList) > 0:
                articlesList.extend(indiaExpressList)
        except:
            pass

        try:
            hindustanTimesList = exploreHindTimLatest()
            if len(hindustanTimesList) > 0:
                articlesList.extend(hindustanTimesList)
        except:
            pass

        try:
            mintList = exploreMintLatest()
            if len(mintList) > 0:
                articlesList.extend(mintList)
        except:
            pass
    except Exception as er:
        print(f"ERROR fetching latest all: {er}")
    return articlesList


lastUploads = {"p1": None, "p2": None, "p3": None}


def check3TimeDifference():
    try:
        global lastUploads
        if not (all(lastUploads["p1"] and lastUploads["p2"] and lastUploads["p3"])):
            return True
        t1, t2, t3 = lastUploads["p1"], lastUploads["p2"], lastUploads["p3"]

        t1time = datetime.fromtimestamp(t1)
        t2time = datetime.fromtimestamp(t2)
        t3time = datetime.fromtimestamp(t3)

        if t3time.hour == t2time.hour and t2time.hour == t1time.hour:
            if int((t3 - t2) / 60) < 60 and int((t2 - t1) / 60) < 60:
                return False

        return True
    except:
        return True


def canPostMore():
    try:
        ist = pytz.timezone("Asia/Kolkata")
        current_time = datetime.now(ist)

        global lastUploads
        nowt = int(datetime.now(ist).timestamp())
        if lastUploads["p1"] == None:
            return True
        last = lastUploads["p1"]

        diff = nowt - last
        if diff >= 3500:
            return True
        print(f"Last 3rd post {(diff/60)} minutes ago, Can't post more due to hour quota !")
        return False
    except:
        return True


def storeInstagramPostTime():
    try:
        ist = pytz.timezone("Asia/Kolkata")
        global lastUploads
        now = datetime.now(ist)
        if lastUploads["p2"] != None:
            lastUploads["p1"] = lastUploads["p2"]
        if lastUploads["p3"] != None:
            lastUploads["p2"] = lastUploads["p3"]
        lastUploads["p3"] = int(now.timestamp())
        # print(lastUploads)
    except:
        pass


def instagram():
    try:
        current_time = datetime.now(ist)
        if current_time.hour < 7 or current_time.hour > 23:
            return
        if not canPostMore():
            return
        print("No Night mode & Has quota to post")
        articles = db.get_instagram()
        # print(f"articles:")

        # print(articles)
        # print(f" uploaded articles:")
        uploaded = db.get_instagram_uploaded()
        articlesText = ""
        uploadedText = ""
        randomNum = 546548646
        for art in articles:
            randomNum += 1
            art["id"] = randomNum
            # print(str(art["id"]))
            articlesText += str(art["id"]) + ":" + art["caption"] + ", "
        for art2 in uploaded:
            uploadedText += art2["caption"] + ", "
        # print(articlesText)
        # print(uploadedText)
        # print(f" \n\n")
        jsdat = instagram_filter_approve(articles=articlesText, uploaded=uploadedText)
        # print(jsdat)
        if jsdat["id"]:
            for art in articles:
                if jsdat["id"] == str(art["id"]):
                    print(
                        f"-------------- Article ready to post to instagram --------------"
                    )
                    # print(art["image"], art["text"], art["caption"])
                    create_news_image(news_image_url=art["image"], text=art["text"])
                    caption = (
                        art["caption"]
                        + """
                    .
                    .
                    Follow @kwickpost for more updates.
                    
                    """
                        + str(art["hashtags"])
                    )

                    upload_to_instagram_api(caption=caption)
                    db.insert_instagram_uploaded(
                        text=art["text"], caption=art["caption"]
                    )
                    db.instagram.delete_many({})
                    storeInstagramPostTime()

    except Exception as err:
        print(f"ERROR uploading instagm: {err}")


def upload():
    try:
        allArticles = fetchLatest()
        for article in allArticles:
            # articleContent = getArticleContent(article['url'])
            # if not articleContent:
            #     continue
            if not db.articleExists(
                source=article["source"], sourceId=article["sourceId"]
            ):
                print(f"article found ! from {article['source']}-{article['sourceId']}")
                title, category, keywords, imageUrl, summary, body = genContent(
                    article["url"]
                )
                tempImgUrl = searchImages(title)

                try:
                    if tempImgUrl:

                        teleimageUrl = storeImage(tempImgUrl)
                        if teleimageUrl:
                            imageUrl = teleimageUrl
                except:
                    pass
                if not all((title, keywords, body, imageUrl, category, summary)):
                    continue
                if not askAlreadyExists(articleContent=body):
                    db.createArticle(
                        title=title,
                        context=summary,
                        imageUrl=imageUrl,
                        postData=body,
                        keywords=keywords,
                        category=category,
                        source=article["source"],
                        sourceId=article["sourceId"],
                    )
                    print(f"Article Posted {article['source']}-{article['sourceId']}")
                    try:
                        instaData = can_post_instagram(body)
                        if not all(
                            (
                                instaData,
                                instaData["text"],
                                instaData["caption"],
                                instaData["hashtags"],
                                instaData["priority"],
                            )
                        ):
                            continue
                        db.insert_instagram_post(
                            text=instaData["text"],
                            caption=instaData["caption"],
                            hashtags=instaData["hashtags"],
                            image=imageUrl,
                            priority=instaData["priority"],
                        )
                    except:
                        pass
            if not db.articleExists(
                source=article["source"], sourceId=article["sourceId"]
            ):
                print("Article not Posted !!")

    except Exception as err:
        print(f"ERROR uploading latest all: {err}")
