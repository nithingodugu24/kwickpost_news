import requests, re
from bs4 import BeautifulSoup
from urllib.parse import quote
import os
import requests
from telegraph import Telegraph
from config import DEVELOPMENT_MODE
from werkzeug.utils import secure_filename
from datetime import datetime
import wget

if not DEVELOPMENT_MODE:
    telegraph = Telegraph()
    telegraph.create_account(short_name="short_namekponline")


def getImage(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        }
        resp = requests.get(url)
        soup = BeautifulSoup(resp.text, "html.parser")

        script_tags = soup.find_all("script")

        # Search for the script containing relevant variables
        for script in script_tags:
            if "imageUrl" in script.string:
                # Extract JavaScript content
                javascript_code = script.string

                # Use regex to find thumbnailUrl and imageUrl
                thumbnail_match = re.search(
                    r"thumbnailUrl\s*=\s*'([^']+)';", javascript_code
                )
                image_match = re.search(r"imageUrl\s*=\s*'([^']+)';", javascript_code)

                if thumbnail_match and image_match:
                    thumbnailUrl = (
                        thumbnail_match.group(1).encode().decode("unicode-escape")
                    )
                    imageUrl = image_match.group(1).encode().decode("unicode-escape")
                    if any(ext in imageUrl for ext in [".png", ".jpg", ".jpeg"]):
                        return imageUrl
                    if any(ext in imageUrl for ext in [".png", ".jpg", ".jpeg"]):
                        return thumbnailUrl
                    break
    except:
        pass


def searchImages(query):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        }
        query = quote(query) + "hd%20image"
        url = f"https://www.google.com/search?q={query}&sclient=img&udm=2"
        resp = requests.get(url, headers=headers)
        soup = BeautifulSoup(resp.text, "html.parser")

        divs = soup.find_all("div", attrs={"data-attrid": "images universal"})

        # Print href URLs of anchor tags
        count = 0
        for div in divs:
            if count == 2:
                break
            count += 1
            anchor_tags = div.find_all("a", attrs={"href": True})
            for tag in anchor_tags:
                try:
                    postUrl = f"https://www.google.com/imgres?q={query}&imgrefurl={quote(tag['href'])}&docid={div['data-ref-docid']}&tbnid={div['data-docid']}"
                    imageurl = getImage(postUrl)
                    if imageurl:
                        return imageurl
                except:
                    pass
    except:
        pass


def storeImage(image_url):
    try:

        if not os.path.exists("tmp"):
            os.makedirs("tmp")

        try:
            image_filename = image_url.split("/")[-1]
        except:
            image_filename = f"{int(datetime.now().timestamp())}.jpg"
        image_path = f"tmp/{image_filename}"

        # with open(image_path, "wb") as f:
        #     response = requests.get(image_url)
        #     f.write(response.content)

        wget.download(image_url, image_path)

        with open(image_path, "rb") as f:
            response = telegraph.upload_file(f)
        try:
            os.remove(image_path)
        except:
            pass

        image_src = response[0]["src"]
        image_url_full = f"https://telegra.ph{image_src}"

        return image_url_full
    except Exception as e:
        print(f"Error while storeImage: {e}")
