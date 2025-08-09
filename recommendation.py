import os
import requests
import urllib.parse
from time import sleep
from dotenv import load_dotenv

def get_spotify_access_token(client_id: str, client_secret: str) -> str:
    """
    Requests a Spotify API access token using Client Credentials flow.
    """
    auth_url = "https://accounts.spotify.com/api/token"
    auth_data = {
        "grant_type": "client_credentials"
    }
    
    response = requests.post(auth_url, data=auth_data, auth=(client_id, client_secret))
    
    if response.status_code != 200:
        raise Exception(f"Failed to get access token: {response.status_code}, {response.text}")
    
    return response.json()["access_token"]

# Load .env variables
load_dotenv()
access_token = get_spotify_access_token(
    os.environ.get("SPOTIFY_CLIENT_ID"),
    os.environ.get("SPOTIFY_CLIENT_SECRET")
)

def get_audio_features(track_ids, access_token):
    """
    Fetch audio features for any number of Spotify track IDs, handling chunking automatically.

    Args:
        track_ids (list[str]): List of Spotify track IDs.
        access_token (str): Spotify API access token.

    Returns:
        list[dict]: List of audio feature dictionaries.
    """
    audio_features = []
    headers = {"Authorization": f"Bearer {access_token}"}
    base_url = "https://api.spotify.com/v1/audio-features"

    for i in range(0, len(track_ids), 100):
        chunk = track_ids[i:i + 100]
        ids_param = ",".join(chunk)
        url = f"{base_url}?ids={ids_param}"

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        audio_features.extend(data.get("audio_features", []))

    return audio_features

def search_song_ids(song_names, access_token):
    """
    Searches Spotify for each song name and returns their track IDs.
    
    Args:
        song_names (list): List of song names (optionally with artist names).
        access_token (str): Spotify API access token.
    
    Returns:
        list: List of Spotify track IDs.
    """
    ids = []
    headers = {"Authorization": f"Bearer {access_token}"}
    
    for name in song_names:
        query = urllib.parse.quote(name)
        url = f"https://api.spotify.com/v1/search?q={query}&type=track&limit=1"
        
        response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            raise Exception(f"Search failed for '{name}': {response.status_code}, {response.text}")
        
        results = response.json().get("tracks", {}).get("items", [])
        if results:
            ids.append(results[0]["id"])
        else:
            print(f"⚠️ No results found for: {name}")
    
    return ids

def get_spotify_markets(access_token: str) -> list[str]:
    url = "https://api.spotify.com/v1/markets"
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json().get("markets", [])

def get_top_50_tracks(playlist_id: str, access_token: str) -> list[str]:
    url = f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks"
    headers = {"Authorization": f"Bearer {access_token}"}
    tracks = []
    while url:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        tracks.extend(item["track"]["name"] + " – " +
                       ", ".join(artist["name"] for artist in item["track"]["artists"])
                       for item in data["items"] if item["track"])
        url = data.get("next")
    return tracks

def get_track_titles(track_ids, access_token, delay=0.1):
    """
    Fetch track titles for a list of Spotify track IDs.

    Args:
        track_ids (list[str]): List of Spotify track IDs.
        access_token (str): Spotify API access token.
        delay (float): Optional delay in seconds between requests to avoid rate limits.

    Returns:
        list[str]: List of track titles.
    """
    headers = {"Authorization": f"Bearer {access_token}"}
    titles = []

    for track_id in track_ids:
        url = f"https://api.spotify.com/v1/tracks/{track_id}"
        response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            print(f"Failed to get title for {track_id}: {response.status_code}")
            titles.append(None)  # or skip / handle as you prefer
            continue
        
        data = response.json()
        titles.append(data.get("name", "Unknown Title"))
        
        if delay > 0:
            sleep(delay)  # be gentle to API rate limits

    return titles