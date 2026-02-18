import requests, json
from bs4 import BeautifulSoup
from utils.askAi import askAlreadyExists
import traceback
from database import Database
db = Database()

from utils.articleData import genContent

def getLatestFromMint():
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
                if jsData['@type'] == "ItemList":
                    latestList = jsData['itemListElement']
                    for listItem in latestList:
                        mintId = listItem['url'].split('-')[-1].replace('.html','')
                        if not db.articleExists(mintId, source="MINT"):
                            title, category, keywords, imageUrl,summary, body = genContent(listItem['url'])
                            if not all((title, keywords, body ,imageUrl, category, summary)):
                                continue
                            if not askAlreadyExists(articleContent=body):
                                db.createArticle(
                                    title=title,
                                    context=summary,
                                    imageUrl=imageUrl,
                                    postData=body,
                                    keywords=keywords,
                                    category=category,
                                    source="MINT",
                                    sourceId=mintId
                                )
                            
                    
        else:
            print("invalid response")
    except Exception as e:
        print(f"ERROR getLatestFromMint : {e} ")


def exploreIndExpLatest():
    try:
        url = "https://indianexpress.com/latest-news/"
        resp = requests.get(url)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            articleClasses = soup.find_all('div', class_="articles")
            articles = []
            for article in articleClasses:
                article_dict = {}
                link = article.find('a', href=True)
                if link:
                    article_dict['url'] = link['href']
                    article_dict['id'] = link['href'].split("-")[-1].replace('/','')
                img = article.find('img', src=True)
                if img:
                    article_dict['image'] = img['src']
                title = article.find('h2')
                if title:
                    article_dict['title'] = title.text.strip()
                articles.append(article_dict)
            return articles
        else:
            print("Failed to retrieve the page")
            return []
    except Exception as e:
        print("ERROR exploreIndExpLatest:", e)