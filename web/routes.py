from flask import (
    render_template,
    Flask,
    make_response,
    redirect,
    request,
    session,
    url_for,
    flash,
)
from werkzeug.utils import secure_filename
from database import Database
from datetime import datetime
from config import SESSION_KEY
from utils.renderPages import *
from utils.admin.dashboard import (
    renderDashboard,
    render_editArticle,
    render_deleteArticle,
    render_admin_login,
    render_admin_search,
    render_post_article,
)
import logging
import os

db = Database()
app = Flask(__name__)
app.secret_key = SESSION_KEY


@app.route("/ngadmUser/login", methods=["GET", "POST"])
def login():
    return render_admin_login(request)


@app.route("/ngadmUser/")
def dashboard():
    if session.get("logged_in"):
        return renderDashboard()
    else:
        return redirect(url_for("login"))


@app.route("/age-calculator/")
def age_calc():
    return render_template("age-calculator.html")


@app.route("/ngadmUser/edit_article/<article_id>", methods=["GET", "POST"])
def edit_article(article_id):
    return render_editArticle(article_id=article_id, request=request)


@app.route("/ngadmUser/post_article", methods=["GET", "POST"])
def post_article():
    return render_post_article(request=request)


@app.route("/ngadmUser/delete_article/<article_id>", methods=["POST"])
def delete_article(article_id):
    return render_deleteArticle(article_id)


@app.route("/ngadmUser/search", methods=["GET", "POST"])
def admin_search():
    return render_admin_search(request)


@app.route("/sitemap.xml")
def sitemap():
    current_time = datetime.now(pytz.timezone("Asia/Kolkata"))
    article_time = current_time.strftime("%Y-%m-%dT%H:%M:%S%z")
    article_time = article_time[:-2] + ":" + article_time[-2:]
    resp = make_response(render_template("sitemap.xml", currentTime=article_time))
    resp.headers["Content-Type"] = "text/xml; charset=utf-8"
    return resp


@app.route("/latest-feed.xml")
def latestFeed():
    return renderLatestFeedxml()


@app.route("/news-sitemap.xml")
def newsSitemap():
    return renderNewsSitemap()


@app.route("/manifest.json")
def manifest():
    resp = make_response(render_template("manifest.json"))
    resp.headers["Content-Type"] = "application/json"
    return resp


@app.route("/site.webmanifest")
def webmanifest():
    resp = make_response(render_template("manifest.json"))
    resp.headers["Content-Type"] = "text/plain"
    return resp


@app.route("/browserconfig.xml")
def browserconfig():
    resp = make_response(render_template("browserconfig.xml"))
    resp.headers["Content-Type"] = "text/xml; charset=utf-8"
    return resp


@app.route("/search")
def search():
    query = ""
    try:
        query = request.args.get("q", type=str)
    except:
        pass
    return render_search_page(query=query)


@app.route("/getLatestNews/<int:pageNo>")
def ltnewsPages(pageNo):
    return latestnewspages(pageNo)


@app.route("/<string:category>/<string:pageName>")
def newsPage(category, pageName):
    return renderNewsPage(pageName, request)


@app.route("/images/<string:pid>")
def rimg(pid):
    height = 500
    try:
        height = request.args.get("height", type=int)
    except ValueError:
        pass  # Handle ValueError if height is not provided or not an integer

    return renderImage(pid, height)


@app.route("/<string:category>")
def categoryPage(category):
    return renderCategory(category)


@app.route("/")
def indexPage():
    return renderIndex()
