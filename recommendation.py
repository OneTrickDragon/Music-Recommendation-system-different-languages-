import os
import pickle
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.read_csv("songs.csv")
feature_cols = ["danceability", "energy", "key", "loudness", 
                "mode", "speechiness", "acousticness", "liveness", "tempo", "valence"]


X = df[feature_cols].values

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

similarity_matrix = cosine_similarity(X_scaled)

similarity_df = pd.DataFrame(
    similarity_matrix,
    index=df.index, 
    columns=df.index
)

def get_most_similar(idx: int):
    n = len(df)
    if idx < 0 or idx >= n:
        raise ValueError(f"Index {idx} out of range (0 to {n-1}).")

    sims = similarity_matrix[idx].copy()


    sims[idx] = -1.0

    # Index of most similar track
    most_similar_idx = int(np.argmax(sims))

    base_row = df.iloc[idx]
    sim_row = df.iloc[most_similar_idx]

    base_name = base_row.get("track_name", f"track_{idx}")
    sim_name = sim_row.get("track_name", f"track_{most_similar_idx}")

    base_artist = base_row.get("artist_name", "Unknown artist")
    sim_artist = sim_row.get("artist_name", "Unknown artist")

    print(f"Input index: {idx}")
    print(f"Song:        {base_name} — {base_artist}")
    print()
    print(f"Most similar index: {most_similar_idx}")
    print(f"Song:              {sim_name} — {sim_artist}")
    print(f"Cosine similarity: {sims[most_similar_idx]:.4f}")


if __name__ == "__main__":
    while True:
        user_in = input("Enter a song index (or 'q' to quit): ")
        if user_in.lower() == "q":
            break
        try:
            idx = int(user_in)
            get_most_similar(idx)
        except Exception as e:
            print("Error:", e)