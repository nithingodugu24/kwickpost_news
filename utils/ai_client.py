from openai import OpenAI
from config import OPENAI_API_KEY
import json

class ArticleAI:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = "gpt-3.5-turbo"

    def chat_completion(self, prompt, model=None):
        try:
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error in OpenAI chat_completion: {e}")
            return None

    def generate_json_response(self, prompt):
        """Helper to ensure JSON response handling if needed explicitly in prompt"""
        # Note: newer OpenAI models verify JSON mode, but for 3.5-turbo we rely on prompt engineering
        # or use response_format={"type": "json_object"} if model supports it (gpt-3.5-turbo-1106+)
        try:
             response = self.client.chat.completions.create(
                model="gpt-3.5-turbo-0125",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.7,
            )
             return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"Error in OpenAI generate_json_response: {e}")
            return None
