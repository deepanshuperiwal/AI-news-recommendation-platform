# 📰 AI-Powered Intelligent News Recommendation System

> A scalable AI-powered news platform that automatically retrieves, summarizes, and recommends personalized news articles using NLP, Google Gemini, hybrid recommendation algorithms, and adaptive user behavior learning.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green.svg)
![MongoDB](https://img.shields.io/badge/MongoDB-Database-brightgreen.svg)
![Gemini](https://img.shields.io/badge/Google-Gemini-orange.svg)
![License](https://img.shields.io/badge/License-MIT-blue)

---

# 📌 Overview

The AI-Powered Intelligent News Recommendation System is an end-to-end intelligent news platform designed to provide users with highly personalized news feeds.

Instead of displaying the same trending articles to every user, the system learns individual interests using content metadata and user interaction signals (likes/dislikes), continuously adapting recommendations over time.

The platform integrates:

- 📰 Real-time News Retrieval
- 🤖 AI-powered Summarization
- 🧠 Hybrid Recommendation Engine
- 🔐 Secure Authentication
- 📊 Behavioral User Profiling
- ⚡ FastAPI Backend
- 🗄 MongoDB Database

---

# 🚀 Features

### 📥 Automated News Retrieval
- Fetches live news from NewsData.io API
- Stores articles in MongoDB
- Supports large-scale news ingestion

### 🧠 AI-Powered Summarization
- Generates concise summaries using Google Gemini
- Improves readability and user experience

### 🎯 Hybrid Recommendation Engine
Recommendations are generated using:

- Category
- Creator
- Source
- Country
- Keywords
- Source Priority
- User Preferences
- User Likes
- User Dislikes

### 👤 Adaptive User Profiling
The system continuously learns user interests based on interactions.

✔ Like an article → Increase preference score

✔ Dislike an article → Reduce preference score

✔ Recommendations improve dynamically over time

### ❄ Cold Start Recommendation
For new users without interaction history:

- Initial preferences are collected
- Personalized recommendations generated immediately

### 🔐 Authentication
- Secure Signup/Login
- Password hashing using Bcrypt
- MongoDB user management

### ⚡ REST API
Built using FastAPI for high-performance backend services.

---

# 🏗 System Architecture

```text
                  +----------------------+
                  |  NewsData.io API     |
                  +----------+-----------+
                             |
                             |
                      News Retrieval
                             |
                             ▼
                   +------------------+
                   |    MongoDB       |
                   +------------------+
                             |
                             |
                     Data Processing
                             |
          +------------------+------------------+
          |                                     |
          ▼                                     ▼
  Gemini AI Summarizer               Recommendation Engine
                                             |
               +-----------------------------+
               |
               ▼
      Personalized News Feed
               |
               ▼
     User Likes / Dislikes
               |
               ▼
      Behavioral Learning
               |
               ▼
 Updated Personalized Recommendations
```

---

# 🧠 Recommendation Pipeline

```text
User Signup
      │
      ▼
Choose Initial Preferences
      │
      ▼
Generate Initial Recommendations
      │
      ▼
User Reads Articles
      │
      ▼
Like / Dislike
      │
      ▼
Behavior Profile Update
      │
      ▼
Hybrid Recommendation Engine
      │
      ▼
More Personalized News Feed
```

---

# ⚙ Technology Stack

## Programming Language

- Python

## Backend

- FastAPI

## Database

- MongoDB

## AI / NLP

- Google Gemini API
- Natural Language Processing

## Recommendation System

- Hybrid Recommendation Engine
- Content-Based Filtering
- Behavioral Learning

## Authentication

- Bcrypt Password Hashing

## APIs

- NewsData.io API

---

# 📂 Project Structure

```
News-Recommendation-System/

│── backend/
│      ├── main.py
│      ├── auth.py
│      ├── recommender.py
│      ├── summarizer.py
│      ├── database.py
│
│── models/
│
│── data/
│
│── screenshots/
│
│── requirements.txt
│── README.md
```

---

# 🧮 Recommendation Logic

Each article is ranked using multiple weighted signals.

Final Score =

- Category Match
- Creator Match
- Source Match
- Country Match
- Keyword Match
- Source Priority
- User Preferences
- Like History
- Dislike History

The ranking updates dynamically after every user interaction.

---

# 🔒 Authentication Workflow

```text
Signup
   │
Password Hashing (Bcrypt)
   │
MongoDB Storage
   │
Login
   │
Authentication
   │
Access Personalized Feed
```

---

# 🌐 REST API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | /signup | Register User |
| POST | /login | Login User |
| GET | /recommend/{username} | Personalized Recommendations |
| POST | /like | Like an Article |
| POST | /dislike | Dislike an Article |
---
# 🚀 Future Improvements

- JWT Authentication
- React Frontend
- Bookmark Articles
- Trending News
- Sentiment Analysis
- Multilingual Support
- Vector Embeddings
- RAG-based News Chatbot
- Docker Deployment
- Kubernetes Scaling

---

# 🎯 Applications

- News Platforms
- Personalized Content Delivery
- Media Aggregators
- AI Assistants
- Educational Platforms
- Research Systems

---

# 📊 Skills Demonstrated

- Python
- FastAPI
- MongoDB
- REST API Development
- Recommendation Systems
- Natural Language Processing
- Google Gemini API
- AI Integration
- Hybrid Filtering
- Authentication
- Database Design
- User Behavior Analytics

---

# 👨‍💻 Author

**Deepanshu Periwal**

GitHub: https://github.com/yourusername

LinkedIn: https://linkedin.com/in/yourprofile

Email: your@email.com

---

# ⭐ Support

If you found this project useful, consider giving it a ⭐ on GitHub!

It helps others discover the project and motivates future improvements.

---

## 📜 License

This project is licensed under the MIT License.
