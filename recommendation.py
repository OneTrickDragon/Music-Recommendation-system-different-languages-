import os
from dotenv import load_dotenv
import requests

load_dotenv()


access_token = get_spotify_access_token(os.environ.get("SPOTIFY_CLIENT_ID"), os.environ.get("SPOTIFY_CLIENT_SECRET"))