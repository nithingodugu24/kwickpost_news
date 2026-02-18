from PIL import Image, ImageDraw, ImageFont, ImageFilter
import textwrap
import requests, os
from io import BytesIO
import urllib.parse
import random

overlay_path = "imageGen/new_black_overlay.png"
logo_path = "imageGen/logo_templatev2.png"
from config import INSTAGRAM_ID, INSTAGRAM_ACCESS_TOKEN

instagramId = INSTAGRAM_ID
accessToken = INSTAGRAM_ACCESS_TOKEN


def upload_to_instagram_api(caption):
    try:
        create_url = f"https://graph.facebook.com/v21.0/{instagramId}/media?access_token={accessToken}&image_url=https%3A%2F%2Fkwickpost.online%2Fstatic%2Finstagram_post.jpg%3F{random.randint(1, 9000000)}&caption={urllib.parse.quote(caption)}"
        resp = requests.post(url=create_url)
        if resp.status_code == 200 and resp.json()["id"]:
            containerId = resp.json()["id"]
            publish_url = f"https://graph.facebook.com/v21.0/{instagramId}/media_publish?access_token={accessToken}&creation_id={containerId}"
            resp2 = requests.post(url=publish_url)
            if resp2.status_code != 200:
                print(f"Unable to Publish container: {resp2.text}")
        else:
            print(f"Unable to create container: {resp.text}")
    except Exception as e:
        print(f"Error in upload_to_instagram_api: {e}")
    finally:
        try:
            file_path = "web/static/instagram_post.jpg"
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error in removing file: {e}")


def create_news_image(news_image_url, text):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

        response = requests.get(news_image_url, headers=headers)
        news_image = Image.open(BytesIO(response.content))

        overlay = Image.open(overlay_path)
        logo = Image.open(logo_path)

        max_width = 1080
        max_height = 900

        # Resize the news image
        news_image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        news_width, news_height = news_image.size

        # Create the black background
        background = Image.new("RGB", (1080, 1080), color="black")

        # Create a blurred version of the news image for background effect
        blurred_image = (
            news_image.copy().resize((1081, 1081)).filter(ImageFilter.GaussianBlur(15))
        )
        background.paste(blurred_image, (0, 0))

        # Function to adjust the image to fit
        def image_fit(w, h):
            max_width = 1080
            max_height = 900
            aspect_ratio = w / h
            for _ in range(0, 1080):
                if w >= max_width or h >= max_height:
                    break
                h += 1
                w += aspect_ratio
            return int(w), int(h)

        img_w, img_h = news_image.size
        img_w, img_h = image_fit(img_w, img_h)
        news_image = news_image.resize((img_w, img_h))

        # Center the image on the background
        if img_w >= 1080:
            w_org = 0
        else:
            w_org = abs((max_width - img_w) // 2)

        if img_h >= 1080 or img_h == max_height:
            h_org = 0
        else:
            h_org = abs((max_height - img_h) // 2)

        background.paste(news_image, (w_org, h_org))

        # Paste the overlay
        overlay = overlay.resize((1500, 1080), Image.Resampling.LANCZOS)
        background.paste(overlay, (0, 0), overlay)

        # Add text
        draw = ImageDraw.Draw(background)
        font = ImageFont.truetype("imageGen/Oswald-Medium.ttf", 40)

        # Function to wrap text
        def wrap_text(text, font, max_width):
            lines = []
            words = text.split(" ")
            current_line = ""

            for word in words:
                test_line = current_line + word + " "
                text_bbox = draw.textbbox((0, 0), test_line, font=font)
                text_width = (
                    text_bbox[2] - text_bbox[0]
                )  # Width is the difference between x2 and x1
                if text_width <= max_width:
                    current_line = test_line
                else:
                    lines.append(current_line)
                    current_line = word + " "
            lines.append(current_line)
            return lines

        no_words = len(text.split(" "))
        if no_words < 10:
            text_size = 70
        elif no_words < 15:
            text_size = 65
        elif no_words < 20:
            text_size = 60
        elif no_words < 30:
            text_size = 55
        elif no_words < 40:
            text_size = 45
        else:
            text_size = 40
        if no_words < 100 and no_words > 60:
            text_size = 34
        if no_words > 99:
            text_size = 30

        font = ImageFont.truetype("imageGen/Oswald-Medium.ttf", text_size)

        wrapped_text_lines = wrap_text(text, font, (max_width - 30))
        line_height = (
            draw.textbbox((0, 0), "A", font=font)[3]
            - draw.textbbox((0, 0), "A", font=font)[1]
        )  # Height calculation
        total_text_height = (line_height + 5) * len(wrapped_text_lines)

        if len(wrapped_text_lines) >= 5:
            text_min_start = 660
            text_y = (
                text_min_start
                + (((1080 - text_min_start) - total_text_height) // 2)
                - 10
            )
        else:
            text_min_start = 750
            text_y = (
                text_min_start
                + (((1080 - text_min_start) - total_text_height) // 2)
                - 50
            )
        if len(wrapped_text_lines) >= 10:
            return

        # Center and draw each line of text
        for line in wrapped_text_lines:
            text_bbox = draw.textbbox((0, 0), line, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_x = (max_width - text_width) // 2
            draw.text((text_x, text_y), line, fill="#fff", font=font, spacing=9)
            text_y += line_height + 10

        # Add the logo
        logo = logo.resize((1080, 1080), Image.Resampling.LANCZOS)
        background.paste(logo, (0, 0), logo)

        # Save the image
        background.save("web/static/instagram_post.jpg")
        # background.show()
    except Exception as e:
        print(f"Error while creating image: {e}")


# # Example usage
# create_news_image(
#     "https://www.hindustantimes.com/ht-img/img/2024/10/21/1600x900/S_Jaishankar_and_Justin_Trudeau_1729524850728_1729524850992.jpg",
#     "Indian External Affairs Minister Subrahmanyam Jaishankar has accused Canada of having inconsistent standards in diplomatic relations, citing various examples of perceived bias",
# )
