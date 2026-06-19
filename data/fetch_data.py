import requests
import pandas as pd
import os

os.makedirs("data2", exist_ok=True)

url = "https://hawi.gov.sa/amateur-clubs"

data = requests.get(url).json()

clubs = []

for club in data:
    clubs.append({
        "club_id": club.get("id"),
        "name": club.get("name"),
        "category": club.get("category"),
        "city": club.get("city"),
        "description": club.get("description"),
        "members_count": club.get("membersCount")
    })

pd.DataFrame(clubs).to_csv(
    "data2/clubs.csv",
    index=False,
    encoding="utf-8-sig"
)

print("✅ data2/clubs.csv created")
