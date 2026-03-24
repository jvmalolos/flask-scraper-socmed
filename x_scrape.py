
import tweepy
import keys
import pandas as pd


client = tweepy.Client(bearer_token=keys.bearer_token,
                       wait_on_rate_limit=True)

query = '(dengue OR lamok OR mosquito OR "kagat ng lamok") -is:retweet'

LOCATION_TERMS = [
    "Quezon City", "Manila", "Caloocan", "Pasig", "Makati", "Taguig",
    "Marikina", "Paranaque", "Las Pinas", "Muntinlupa", "Pasay",
    "Cebu", "Cebu City", "Lapu-Lapu", "Mandaue",
    "Davao", "Davao City", "Iloilo", "Bacolod", "Baguio",
    "Cagayan de Oro", "Zamboanga", "General Santos", "Butuan",
    "Bulacan", "Pampanga", "Laguna", "Batangas", "Rizal",
    "Cavite", "Palawan", "Ilocos", "Pangasinan", "Tacloban"
]

def extract_location_words(text: str) -> str:
    text_lower = (text or "").lower()
    found = []
    for term in LOCATION_TERMS:
        if term.lower() in text_lower and term not in found:
            found.append(term)
    return "; ".join(found)

response = client.search_recent_tweets(
    query=query,
    max_results=10,
    tweet_fields=["created_at", "geo", "author_id", "text"],
    expansions=["author_id", "geo.place_id"],
    user_fields=["location"],
    place_fields=["full_name", "name", "country", "country_code", "place_type"]
)

users = {}
places = {}

if response.includes:
    for user in response.includes.get("users", []):
        users[user.id] = user
    for place in response.includes.get("places", []):
        places[place.id] = place

rows = []

if response.data:
    for tweet in response.data:
        user = users.get(tweet.author_id)
        user_location = getattr(user, "location", None) if user else None

        place_id = None
        place = None
        if tweet.geo and "place_id" in tweet.geo:
            place_id = tweet.geo["place_id"]
            place = places.get(place_id)

        rows.append({
            "text": tweet.text,
            "date": tweet.created_at,
            "user_location": user_location,
            "location_words_in_text": extract_location_words(tweet.text),
            "place_id": place_id,
            "place_name": getattr(place, "name", None) if place else None,
            "place_full_name": getattr(place, "full_name", None) if place else None,
            "place_country": getattr(place, "country", None) if place else None,
            "place_country_code": getattr(place, "country_code", None) if place else None,
            "place_type": getattr(place, "place_type", None) if place else None,
        })

df = pd.DataFrame(rows)
df.to_csv("bantay_lamok_tweepy_recent.csv", index=False, encoding="utf-8-sig")
print(df)
