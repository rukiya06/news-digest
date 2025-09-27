from flask import Flask, request, jsonify
import requests
import smtplib
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv
from flask_cors import CORS

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Allow frontend requests

# API keys
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# Email credentials
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")

# Topic → keyword mapping
TOPIC_KEYWORDS = {
    "climate": "climate OR environment OR weather",
    "technology": "technology OR tech OR gadgets OR AI",
    "sports": "sports OR football OR cricket OR olympics",
    "politics": "politics OR government OR election",
    "healthcare": "health OR medicine OR covid",
    "business": "business OR market OR finance",
    "science": "science OR research OR innovation",
    "education": "education OR schools OR universities",
    "entertainment": "entertainment OR movies OR music",
    "offers": "offers OR discounts OR sales"
}

# Region → country code mapping
REGION_MAP = {
    "india": "in",
    "usa": "us",
    "uk": "gb",
    "canada": "ca",
    "australia": "au",
    "germany": "de",
    "france": "fr",
    "japan": "jp",
    "china": "cn",
    "brazil": "br"
}

@app.route("/", methods=["GET"])
def home():
    return "✅ News Digest Backend is Running!"

@app.route("/subscribe", methods=["POST"])
def subscribe():
    try:
        data = request.json
        email = data.get("email")
        topic = data.get("topic", "general").lower()
        region = data.get("region", "india").lower()
        frequency = data.get("frequency", "daily").capitalize()

        if not email:
            return jsonify({"status": "error", "message": "Email is required"}), 400

        # ✅ Weather
        weather_url = f"http://api.openweathermap.org/data/2.5/weather?q={region}&appid={WEATHER_API_KEY}&units=metric"
        weather_res = requests.get(weather_url).json()
        if "main" in weather_res:
            weather_info = f"{weather_res['weather'][0]['description'].capitalize()}, {weather_res['main']['temp']}°C"
        else:
            weather_info = "Weather data unavailable."

        # ✅ News (use keyword search for richer results)
        keyword = TOPIC_KEYWORDS.get(topic, topic)

        news_url = f"https://newsapi.org/v2/everything?q={keyword}&language=en&sortBy=publishedAt&pageSize=5&apiKey={NEWS_API_KEY}"
        news_res = requests.get(news_url).json()

        articles = news_res.get("articles", [])[:5]

        if not articles:
            news_summary = "No news found."
        else:
            # Headline + summary + link
            news_summary = "\n\n".join([
                f"📰 {a.get('title','No title')}\n"
                f"📄 {a.get('description','(No description available)')}\n"
                f"🔗 {a.get('url','')}"
                for a in articles
            ])

        # ✅ Build email
        body = f"""
Hello,

Here is your {frequency} News Digest:

🌦 Weather in {region.capitalize()}: {weather_info}

📰 Top {topic.capitalize()} News:

{news_summary}

Regards,
News Digest Service
"""

        msg = MIMEText(body)
        msg["Subject"] = f"{frequency} Digest - {topic.capitalize()} ({region.capitalize()})"
        msg["From"] = EMAIL_USER
        msg["To"] = email

        # ✅ Send email
        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, email, msg.as_string())
        server.quit()

        return jsonify({"status": "success", "message": "Email sent!"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
