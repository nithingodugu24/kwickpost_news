import json
from database import Database
from utils.ai_client import ArticleAI

db = Database()
ai_client = ArticleAI()

def aiRequest(prompt):
    """
    Direct replacement for the old aiRequest, returns string content.
    """
    return ai_client.chat_completion(prompt)

def askAI(prompt):
    """
    Generates a full article based on a prompt context.
    The prompt construction is preserved from the original code but optimized for OpenAI.
    """
    try:
        # Constructing the complex prompt for article generation
        full_prompt = (
            "I will give you article data. Rephrase that version into a long, 100% unique, creative, "
            "and human-like article of a minimum of 400 words using headings and sub-headings. "
            "Use simple Indian English. Ensure the article is plagiarism-free. "
            "Format the body as HTML (inside a div) with lists, bold, italics, etc. "
            "Include a top-ranking SEO-friendly title, keywords, category, short summary. "
            "Output must be a valid JSON object with keys: title, keywords (list), category, summary, body (HTML string). "
            f"Here is the data: {prompt}"
        )
        
        # We use the JSON specific helper for this structured data requirement
        response = ai_client.generate_json_response(full_prompt)
        
        # The original code expected a JSON string in some paths or dict in others. 
        # The replaced `aiRequest` returns string, but `askAI` seems to be used where structure is needed.
        # However, checking `articleData.py`, it expects `ai_data` to be a dict. 
        # Our `generate_json_response` returns a dict.
        return response

    except Exception as err:
        print(f"ERROR askAI: {err}")
        return None


def generateArticleContent(articleBody):
    try:
        # Refined prompt for JSON generation
        prompt = f"""
        Analyze the following article information and generate a response in strictly valid JSON format.
        
        {{
            "title": "A top ranking, SEO-friendly title in simple Indian English (50-60 chars).",
            "keywords": ["List", "of", "relevant", "keywords"],
            "category": "One from: [News, World, India, Business, Lifestyle, Entertainment, Education, Politics, Sports, Technology]",
            "summary": "A short summary of the article.",
            "body": "A comprehensive, 100% unique, human-like article body (min 500 words) in Indian English. Format as HTML inside a div (headings, subheadings, lists, tables). No publisher names/dates. Be informative."
        }}

        Article Data:
        {articleBody}
        """
        
        return ai_client.generate_json_response(prompt)
    except Exception as er:
        print(f"ERROR generateArticleContent: {er}")
        return None


def getTrending(allArticles):
    try:
        prompt = (
            'Prioritize the following latest articles (format id:headline) into a top 10 trending list. '
            'Focus on major effects, breaking news, happiness/sadness/accidents. '
            'Return STRICTLY a JSON object with keys "t1" through "t10" mapping to the respective article IDs. '
            f'Headlines: {allArticles}'
        )
        # Using generate_json_response ensures we get a dict back, which matches usage expectations
        return ai_client.generate_json_response(prompt)
    except Exception as err:
        print(f"ERROR getTrending: {err}")
        return None


def can_post_instagram(article):
    try:
        prompt = (
            'Analyze this article to see if it qualifies as "breaking news" for an Instagram post. '
            'If not important, return a JSON with "priority": 0. '
            'If important, return JSON with: '
            '"text": "Short headline (max 60 words) for image", '
            '"caption": "Detailed description (max 1500 chars)", '
            '"hashtags": "Related hashtags", '
            '"priority": 10. '
            f'Article info: {article}'
        )
        return ai_client.generate_json_response(prompt)
    except Exception as err:
        print(f"ERROR can_post_instagram: {err}")
        return None


def instagram_filter_approve(articles, uploaded):
    try:
        prompt = (
            'Filter these articles for Instagram. Remove duplicates and non-breaking news. '
            'Check against already uploaded list. '
            'Return valid JSON: {"id": "<news-id>"} for the single best article to post. '
            'If nothing to post, return {"id": null}. '
            f'New Articles: {articles}. Already Uploaded: {uploaded}'
        )
        return ai_client.generate_json_response(prompt)
    except Exception as e:
        print(f"Error instagram_filter_approve: {e}")
        return None


def askAlreadyExists(articleContent):
    try:
        headlines = ""
        # Assuming db is initialized globally
        articles = db.getLatestArticles(20, fields={"_id": 1, "title": 1})
        for article in articles:
            headlines += f"{article['title']}, "
            
        prompt = (
            f"Here is a list of existing headlines: {headlines}. "
            f"Check if the following content matches or covers the same topic as any of them. "
            "Return JSON: {\"status\": \"True\"} if it exists/matches, {\"status\": \"False\"} otherwise. "
            f"Content: {articleContent}"
        )
        
        response = ai_client.generate_json_response(prompt)
        if response and "status" in response:
            return response["status"].lower() == "true"
        return False
        
    except Exception as err:
        print(f"ERROR askAlreadyExists: {err}")
        return False
