
# KwickPost – AI-Powered News Aggregation & Publishing Platform

KwickPost is an end-to-end automated news aggregation and AI-driven content generation system. The platform collects breaking news from leading Indian publications, intelligently rewrites the content using AI for uniqueness and SEO optimization, and publishes it through a web dashboard and automated Instagram posting workflow.

It demonstrates practical integration of web scraping, AI content processing, image generation, and social media automation in a production-style architecture.

---

## Key Features

### Intelligent News Aggregation

* Scrapes latest headlines from trusted Indian news sources:

  * India Today
  * Indian Express
  * Hindustan Times
  * LiveMint
* Automatically extracts article content, metadata, and images.

### AI Content Rewriting & SEO Optimization

* Uses OpenAI GPT models to:

  * Rewrite articles to ensure uniqueness
  * Generate SEO-friendly titles
  * Create summaries and keyword tags
  * Optimize readability and structure

###  Trending Story Detection

* Analyzes and ranks stories using a custom scoring algorithm.
* Identifies high-engagement and trending topics automatically.

### Automated Instagram Publishing

* Dynamically generates branded news cards.
* Adds overlays, titles, and captions.
* Publishes directly to Instagram via API integration.

### Web Dashboard

* Admin login system.
* Manage articles, review AI-generated content.
* Trigger publishing workflows.

---

## System Architecture Overview

```
News Sources → Scraper → AI Rewriter → MongoDB → Web Dashboard
                                           ↓
                                  Instagram Automation Bot
```

---

## 🛠 Tech Stack

### Backend

* Python
* Flask

### Database

* MongoDB (Atlas Cloud)

### AI Integration

* OpenAI API (GPT-3.5 / GPT-4)

### Scraping & Data Processing

* BeautifulSoup4
* Requests

### Image Processing

* Pillow (PIL)

### Authentication

* Environment-based secure configuration

---

## ⚙️ Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/nithingodugu24/kwickpost_news.git
cd kwickpost_news
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the example file:

```bash
cp .env.example .env
```

Update `.env` with your credentials:

* `MONGODB_URL` – MongoDB connection string
* `OPENAI_API_KEY` – OpenAI API key
* `INSTAGRAM_ID` – Instagram Business ID
* `ACCESS_TOKEN` – Instagram Graph API token
* `ADMIN_USERNAME` – Admin login
* `PASSWORD` – Admin password

---

### 4. Run the Application

```bash
python main.py
```

The app will start on:

```
http://localhost:5000
```

---

##  Project Structure

```
kwickpost_news/
│
├── main.py                 # Application entry point
├── config.py               # Environment & configuration management
│
├── web/                    # Flask routes, templates, static files
│
├── utils/
│   ├── uploadArticles.py   # News scraping logic
│   ├── askAi.py            # OpenAI interaction layer
│   ├── instagram_upload.py # Image generation & Instagram automation
│
├── imageGen/               # Fonts, templates, overlays for news cards
├── database/               # MongoDB connection & helpers
└── requirements.txt
```

---


## Highlights

This project demonstrates:

* Real-world AI API integration
* Full-stack backend architecture
* Automation workflows
* Cloud database integration
* Secure configuration handling
* Social media API integration
* Production-style project structuring

---

## License

This project is licensed under the MIT License.

---
