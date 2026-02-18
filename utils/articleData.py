import requests
import json, re
from bs4 import BeautifulSoup
from utils.askAi import generateArticleContent


def clean_string(s):
    s = s.replace('\n', ' ').replace('\r', '')
    s = re.sub(' +', ' ', s)
    s = s.strip()
    return s


def getArticleContent(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
        }
        resp = requests.get(url, headers=headers)
        
        if resp and resp.text and 'articleBody' in resp.text:
            soup = BeautifulSoup(resp.text, "lxml")
            json_scripts = soup.find_all("script", type='application/ld+json')
            for idx, script in enumerate(json_scripts, start=1):
                try:
                    json_data = json.loads(clean_string(script.string))
                    if json_data.get('@type') == "NewsArticle" and '/opinion/' not in json_data.get('url', ''):
                        return json_data
                except json.JSONDecodeError as e:
                    print(f"Error decoding JSON in {url} script ={idx}: {e}")
                    
    except Exception as err:
        print(f"Error get_article_content: {err}")

    return None

def genContent(url):
    try:
        news_data = getArticleContent(url)
        if not news_data:
            return None, None, None, None, None, None
        
        image_url = news_data.get('image')
        if isinstance(image_url, dict):
            image_url = image_url.get('url')
        elif not isinstance(image_url, str):
            image_url = None

        news_body = news_data.get('articleBody')
        if not news_body:
            print(f"No article body found for URL: {url}")
            return None, None, None, None, None, None

        try:
            ai_data = generateArticleContent(news_body)
            if isinstance(ai_data, dict):
                return (
                    ai_data.get('title'),
                    ai_data.get('category'),
                    ai_data.get('keywords'),
                    image_url,
                    ai_data.get('summary'),
                    ai_data.get('body')
                )
            else:
                print(f"Unexpected type for ai_data: {type(ai_data)}")
        except Exception as e:
            print(f"Error processing AI response: {e}")

    except Exception as err:
        print(f"Error gen_content: {err}")

    return None, None, None, None, None, None

