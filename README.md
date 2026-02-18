# Kwickpost - Automated News Aggregator & Generator

Kwickpost is an automated news aggregation and content generation platform. It fetches late-breaking news from various sources, rewrites them using AI (OpenAI) to be unique and SEO-friendly, and publishes them to a web interface. It also features an automated Instagram posting bot that creates and uploads news cards.

## Features

- **Automated News Fetching**: Scrapes latest news from top Indian news sources (India Today, Indian Express, Hindustan Times, LiveMint).
- **AI Content Generation**: Uses OpenAI (GPT-3.5/4) to rewrite articles, generate SEO titles, summaries, and keywords.
- **Instagram Automation**: Automatically generates news images with overlays and captions, and posts them to Instagram.
- **Trending Algorithm**: AI-driven analysis to identify and rank trending stories.

## Tech Stack

- **Backend**: Python, Flask
- **Database**: MongoDB (Atlas)
- **AI**: OpenAI API
- **Image Processing**: Pillow (PIL)
- **Scraping**: BeautifulSoup4, Requests

## Setup & Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/kwickpost.git
    cd kwickpost
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Configuration:**
    - Copy `.env.example` to `.env`:
        ```bash
        cp .env.example .env
        ```
    - Fill in your secrets in `.env`:
        - `MONGODB_URL`: Your MongoDB connection string.
        - `OPENAI_API_KEY`: Your OpenAI API key.
        - `INSTAGRAM_ID` & `ACCESS_TOKEN`: For Instagram publishing.
        - `ADMIN_USERNAME` & `PASSWORD`: For dashboard access.

4.  **Run the application:**
    ```bash
    python main.py
    ```

## Project Structure

- `main.py`: Entry point of the application.
- `config.py`: Configuration management.
- `web/`: Flask routes, templates, and static files.
- `utils/`: Core logic for scraping (`uploadArticles.py`), AI interaction (`askAi.py`), and image generation (`instagram_upload.py`).
- `imageGen/`: Assets for image generation (fonts, overlays).
- `database/`: Database connection and helper classes.

## License

[MIT License](LICENSE)
