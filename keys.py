import os
from dotenv import load_dotenv

load_dotenv()

consumer_key = os.getenv('X_CONSUMER_KEY', '')
consumer_secret = os.getenv('X_CONSUMER_SECRET', '')
access_token = os.getenv('X_ACCESS_TOKEN', '')
access_token_secret = os.getenv('X_ACCESS_TOKEN_SECRET', '')
bearer_token = os.getenv('X_BEARER_TOKEN', '')
