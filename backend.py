import bcrypt
import math
import random
from pymongo import MongoClient
import google.genai as genai
from dotenv import load_dotenv

load_dotenv()

# =========================
# 🔗 DB SETUP
# =========================
client = MongoClient("mongodb://localhost:27017/")
db = client["App"]

users_col = db["users"]
articles_col = db["test"]

# =========================
# 🔑 GEMINI
# =========================
client_ai = genai.Client()

# =========================
# OPTIONS
# =========================
CATEGORIES = ["technology", "business", "sports", "health", "entertainment", "science"]
COUNTRIES = ["us", "in", "uk", "ca", "au"]

# =========================
# SELECT FUNCTION
# =========================
def select_options(options, title):

    print(f"\nSelect {title}:")

    for i, opt in enumerate(options, 1):
        print(f"{i}. {opt}")

    choices = input("Enter numbers: ").split(",")

    selected = []
    for c in choices:
        if c.strip().isdigit():
            idx = int(c.strip()) - 1
            if 0 <= idx < len(options):
                selected.append(options[idx])

    return selected


# =========================
# 🔐 SIGNUP (WITH PREF FIRST)
# =========================
def signup():

    username = input("Username: ")
    password = input("Password: ")

    if users_col.find_one({"username": username}):
        print("❌ Username exists")
        return

    print("\n--- Select Preferences (IMPORTANT) ---")

    categories = select_options(CATEGORIES, "Categories")
    countries = select_options(COUNTRIES, "Countries")

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

    users_col.insert_one({
        "username": username,
        "password": hashed,
        "preferences": {
            "preferred_categories": categories,
            "preferred_countries": countries
        },
        "liked_categories": [],
        "disliked_categories": [],
        "seen_articles": []
    })

    print("✅ Signup complete with preferences!")


# =========================
# 🔐 LOGIN
# =========================
def login():

    username = input("Username: ")
    password = input("Password: ")

    user = users_col.find_one({"username": username})

    if not user:
        print("❌ User not found")
        return None

    if bcrypt.checkpw(password.encode(), user["password"]):
        print("✅ Login success")
        return username

    print("❌ Wrong password")
    return None


# =========================
# 🎯 RECOMMENDER (FINAL FIXED)
# =========================
def recommend(username, top_k=5):

    user = users_col.find_one({"username": username})

    prefs = user.get("preferences", {})
    liked = user.get("liked_categories", [])
    disliked = user.get("disliked_categories", [])
    seen = user.get("seen_articles", [])

    articles = list(articles_col.find())

    results = []
    seen_titles = set()

    for article in articles:

        title = article.get("title")

        # ❌ remove duplicates
        if title in seen_titles:
            continue
        seen_titles.add(title)

        # ❌ remove seen articles
        if article["_id"] in seen:
            continue

        score = 0

        cat = article.get("category", [])
        country = article.get("country", [])

        # base preference
        score += 3 * len(set(cat) & set(prefs.get("preferred_categories", [])))
        score += 2 * len(set(country) & set(prefs.get("preferred_countries", [])))

        # learning (VERY STRONG)
        score += 5 * len(set(cat) & set(liked))
        score -= 4 * len(set(cat) & set(disliked))

        # source priority scaled
        score += 2 * math.log1p(article.get("source_priority", 0))

        # exploration
        score += random.uniform(0, 2)

        if score > 0:
            results.append((article, score))

    # shuffle + sort
    random.shuffle(results)
    results.sort(key=lambda x: x[1], reverse=True)

    final = results[:top_k]

    # store seen
    for article, _ in final:
        users_col.update_one(
            {"username": username},
            {"$addToSet": {"seen_articles": article["_id"]}}
        )

    return final


# =========================
# 👍 LIKE
# =========================
def like_article(username, article):

    categories = article.get("category", [])

    users_col.update_one(
        {"username": username},
        {
            "$addToSet": {"liked_categories": {"$each": categories}},
            "$pull": {"disliked_categories": {"$in": categories}}
        }
    )

    print("👍 Liked → system learning...")


# =========================
# 👎 DISLIKE
# =========================
def dislike_article(username, article):

    categories = article.get("category", [])

    users_col.update_one(
        {"username": username},
        {
            "$addToSet": {"disliked_categories": {"$each": categories}},
            "$pull": {"liked_categories": {"$in": categories}}
        }
    )

    print("👎 Disliked → system learning...")


# =========================
# 🤖 GEMINI SUMMARY
# =========================
def generate_summary(article):

    if article.get("ai_summary"):
        return article["ai_summary"]

    text = f"{article.get('title')} {article.get('description')}"

    try:
        response = client_ai.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=f"Summarize in 2 lines:\n{text}"
        )

        summary = response.text

        articles_col.update_one(
            {"_id": article["_id"]},
            {"$set": {"ai_summary": summary}}
        )

        return summary

    except Exception as e:
        return str(e)


# =========================
# 🧪 MENU
# =========================
current_user = None
feed = []

while True:

    if current_user:
        print("\n1. Feed\n2. Like\n3. Dislike\n4. Summary\n5. Logout\n6. Exit")
    else:
        print("\n1. Signup\n2. Login\n3. Exit")

    choice = input("Choice: ")

    # NOT LOGGED
    if not current_user:

        if choice == "1":
            signup()

        elif choice == "2":
            current_user = login()

        elif choice == "3":
            break

    # LOGGED IN
    else:

        if choice == "1":
            feed = recommend(current_user)

            print("\nFeed:\n")
            for i, (a, s) in enumerate(feed):
                print(f"{i}. {a.get('title')} → {round(s,2)}")

        elif choice == "2":
            idx = int(input("Index: "))
            like_article(current_user, feed[idx][0])

            print("\n🔄 Refreshing feed...\n")
            feed = recommend(current_user)

        elif choice == "3":
            idx = int(input("Index: "))
            dislike_article(current_user, feed[idx][0])

            print("\n🔄 Refreshing feed...\n")
            feed = recommend(current_user)

        elif choice == "4":
            idx = int(input("Index: "))
            print("\n🧠 Summary:\n")
            print(generate_summary(feed[idx][0]))

        elif choice == "5":
            current_user = None
            print("🔒 Logged out")

        elif choice == "6":
            break