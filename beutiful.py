"""
Flask REST API — The Vandana Times
Install: pip install flask flask-cors pymongo bcrypt google-genai python-dotenv requests beautifulsoup4
Run:     python app.py

Key facts about the data:
  - Article _id  = integer  (NOT ObjectId)
  - Article URL  = "link"   (NOT "url")
  - category / country may be a list OR a single string — both handled
"""

import bcrypt
import math
import random

from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import google.genai as genai
from dotenv import load_dotenv
import requests as http_requests
from bs4 import BeautifulSoup

load_dotenv()

app = Flask(__name__)
CORS(app)

# ─── DB ───────────────────────────────────────────────────────────────────────
client_db    = MongoClient("mongodb://localhost:27017/")
db           = client_db["App"]
users_col    = db["users"]
articles_col = db["test"]

# ─── GEMINI ───────────────────────────────────────────────────────────────────
client_ai = genai.Client()


# ─── HELPERS ──────────────────────────────────────────────────────────────────
def serialize(doc):
    """Make a MongoDB doc JSON-serialisable."""
    doc = dict(doc)
    # _id is an int — JSON handles it natively, no conversion needed
    # Convert datetime → ISO string
    if "published_date" in doc and hasattr(doc["published_date"], "isoformat"):
        doc["published_date"] = doc["published_date"].isoformat()
    return doc


def to_int_id(raw):
    """Safely convert article_id (arrives as int or str) to int."""
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


def as_list(val):
    """Return val as a list regardless of whether it's a string, list, or None."""
    if val is None:
        return []
    if isinstance(val, list):
        return val
    return [val]


def recommend(username, top_k=10):
    user     = users_col.find_one({"username": username})
    prefs    = user.get("preferences", {})
    liked    = user.get("liked_categories", [])
    disliked = user.get("disliked_categories", [])
    seen     = set(user.get("seen_articles", []))   # set of ints

    articles    = list(articles_col.find())
    results     = []
    seen_titles = set()

    for article in articles:
        title = article.get("title")
        if not title:
            continue
        if title in seen_titles:
            continue
        seen_titles.add(title)

        if article["_id"] in seen:
            continue

        cat     = as_list(article.get("category"))
        country = as_list(article.get("country"))

        score  = 0
        score += 3 * len(set(cat) & set(prefs.get("preferred_categories", [])))
        score += 2 * len(set(country) & set(prefs.get("preferred_countries", [])))
        score += 5 * len(set(cat) & set(liked))
        score -= 4 * len(set(cat) & set(disliked))
        score += 2 * math.log1p(article.get("source_priority") or 0)
        score += random.uniform(0, 2)

        if score > 0:
            results.append((article, score))

    random.shuffle(results)
    results.sort(key=lambda x: x[1], reverse=True)
    final = results[:top_k]

    for article, _ in final:
        users_col.update_one(
            {"username": username},
            {"$addToSet": {"seen_articles": article["_id"]}}
        )

    return final


# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/signup", methods=["POST"])
def signup():
    data       = request.json or {}
    username   = data.get("username", "").strip()
    password   = data.get("password", "")
    categories = data.get("categories", [])
    countries  = data.get("countries",  [])

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400
    if users_col.find_one({"username": username}):
        return jsonify({"error": "Username already exists."}), 409

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    users_col.insert_one({
        "username": username,
        "password": hashed,
        "preferences": {
            "preferred_categories": categories,
            "preferred_countries":  countries
        },
        "liked_categories":    [],
        "disliked_categories": [],
        "seen_articles":       []
    })
    return jsonify({"message": "Signup successful."}), 201


@app.route("/login", methods=["POST"])
def login():
    data     = request.json or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = users_col.find_one({"username": username})
    if not user:
        return jsonify({"error": "User not found."}), 404
    if not bcrypt.checkpw(password.encode(), user["password"]):
        return jsonify({"error": "Wrong password."}), 401

    return jsonify({"message": "Login successful.", "username": username}), 200


@app.route("/feed", methods=["GET"])
def feed():
    username = request.args.get("username", "").strip()
    if not username:
        return jsonify({"error": "Username required."}), 400
    if not users_col.find_one({"username": username}):
        return jsonify({"error": "User not found."}), 404

    results  = recommend(username, top_k=10)
    articles = []
    for article, score in results:
        doc = serialize(article)
        doc["score"] = round(score, 2)
        articles.append(doc)

    return jsonify({"articles": articles}), 200


@app.route("/like", methods=["POST"])
def like():
    data       = request.json or {}
    username   = data.get("username")
    article_id = to_int_id(data.get("article_id"))

    if article_id is None:
        return jsonify({"error": "Invalid article_id."}), 400

    article = articles_col.find_one({"_id": article_id})
    if not article:
        return jsonify({"error": f"Article {article_id} not found."}), 404

    categories = as_list(article.get("category"))
    users_col.update_one(
        {"username": username},
        {
            "$addToSet": {"liked_categories":    {"$each": categories}},
            "$pull":     {"disliked_categories": {"$in": categories}}
        }
    )
    return jsonify({"message": "Liked."}), 200


@app.route("/dislike", methods=["POST"])
def dislike():
    data       = request.json or {}
    username   = data.get("username")
    article_id = to_int_id(data.get("article_id"))

    if article_id is None:
        return jsonify({"error": "Invalid article_id."}), 400

    article = articles_col.find_one({"_id": article_id})
    if not article:
        return jsonify({"error": f"Article {article_id} not found."}), 404

    categories = as_list(article.get("category"))
    users_col.update_one(
        {"username": username},
        {
            "$addToSet": {"disliked_categories": {"$each": categories}},
            "$pull":     {"liked_categories":    {"$in": categories}}
        }
    )
    return jsonify({"message": "Disliked."}), 200


def scrape_article_text(url, max_chars=8000):
    """
    Fetch the article page and extract clean body text.
    Falls back gracefully — never raises.
    Returns (text, error_string_or_None).
    """
    if not url:
        return None, "No link available for this article."

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }

    try:
        resp = http_requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
    except http_requests.exceptions.Timeout:
        return None, "Request timed out while fetching the article."
    except http_requests.exceptions.RequestException as e:
        return None, f"Could not fetch article: {str(e)}"

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove clutter
    for tag in soup(["script", "style", "nav", "header", "footer",
                     "aside", "form", "noscript", "iframe", "figure"]):
        tag.decompose()

    # Try article body first, fall back to full page text
    article_tag = (
        soup.find("article") or
        soup.find("div", {"class": lambda c: c and any(
            kw in c.lower() for kw in ["article", "post-body", "story", "content", "entry"]
        )}) or
        soup.find("main")
    )

    raw = (article_tag or soup).get_text(separator=" ", strip=True)

    # Collapse whitespace and cap length
    import re
    cleaned = re.sub(r"\s+", " ", raw).strip()
    return cleaned[:max_chars], None


@app.route("/summary", methods=["POST"])
def summary():
    data       = request.json or {}
    article_id = to_int_id(data.get("article_id"))

    if article_id is None:
        return jsonify({"error": "Invalid article_id."}), 400

    article = articles_col.find_one({"_id": article_id})
    if not article:
        return jsonify({"error": f"Article {article_id} not found."}), 404

    # Return cached summary immediately
    if article.get("ai_summary"):
        return jsonify({"summary": article["ai_summary"]}), 200

    # # ── Step 1: scrape full article from link ──────────────────────────────────
    link = article.get("link", "")
    # full_text, scrape_err = scrape_article_text(link)

    # if full_text and len(full_text) > 200:
    #     # Got enough content from the page
    #     content_for_ai = full_text
    #     source_note    = ""
    # else:
    #     # Scraping failed or returned too little — fall back to title + description
    #     fallback = f"{article.get('title', '')} {article.get('description', '')}".strip()
    #     if not fallback:
    #         return jsonify({"error": scrape_err or "No content available to summarise."}), 400
    #     content_for_ai = fallback
    #     source_note    = " (summarised from headline and description as full article could not be fetched)"

    # ── Step 2: send to Gemini ─────────────────────────────────────────────────
    prompt = (
        "You are a professional news summariser. "
        "Read the provided article link and generate a clear, concise summary in 3-4 sentences. "
        "Focus on the key facts: who, what, when, where, and why. "
        "The Summary should be engaging, captivating, compelling.\n"
        "Do not add opinions or information not in the text.\n"
        f"Article: {link}\n"
    )

    try:
        response = client_ai.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt
        )
        summary_text = response.text.strip()

        # Cache in DB so repeat requests are instant
        articles_col.update_one(
            {"_id": article_id},
            {"$set": {"ai_summary": summary_text}}
        )

        return jsonify({"summary": summary_text}), 200

    except Exception as e:
        return jsonify({"error": f"Gemini error: {str(e)}"}), 500


# ─── RUN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, port=5000)
