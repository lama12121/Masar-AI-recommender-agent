import random
import pandas as pd
from faker import Faker
fake = Faker("ar_SA")
cities = {
    "Jeddah": (21.5433, 39.1728),
    "Riyadh": (24.7136, 46.6753),
    "Dammam": (26.4207, 50.0888),
    "Khobar": (26.2794, 50.2080)
}
hobbies = [
    "Photography", "AI", "Coding", "Reading", "Sports",
    "Travel", "Cooking", "Design", "Music", "Gaming",
    "Writing", "Fitness", "Robotics", "Science", "Art",
    "Finance", "Entrepreneurship", "Marketing", "Cybersecurity",
    "Data Science", "Education", "Fashion", "Architecture",
    "Astronomy", "Languages"
]
# Generate Districts
districts = []

for city, (lat, lng) in cities.items():
    for i in range(10):
        districts.append({
            "district_id": f"{city}_D{i}",
            "city": city,
            "lat": lat + random.uniform(-0.05, 0.05),
            "lng": lng + random.uniform(-0.05, 0.05)
        })

districts_df = pd.DataFrame(districts)

clubs = []

for i in range(50):
    city = random.choice(list(cities.keys()))
    hobby = random.choice(hobbies)

    lat, lng = cities[city]

    clubs.append({
        "club_id": i,
        "club_name": f"{hobby} Club {i}",
        "hobby": hobby,
        "city": city,
        "lat": lat + random.uniform(-0.03, 0.03),
        "lng": lng + random.uniform(-0.03, 0.03)
    })

clubs_df = pd.DataFrame(clubs)
first_names = ["محمد", "عبدالله", "خالد", "فهد",
               "سارة", "نورة", "ريم", "لينا", "علي", "عبدالرحمن"]
last_names = ["الشهري", "الغامدي", "العتيبي",
              "الحربي", "الزهراني", "السبيعي", "القحطاني"]

name = random.choice(first_names) + " " + random.choice(last_names)


def generate_arabic_name():
    first = random.choice(first_names)
    last = random.choice(last_names)
    return f"{first} {last}"


users = []

for i in range(1000):
    d = random.choice(districts)

    users.append({
        "user_id": i,
        "name": generate_arabic_name(),
        "city": d["city"],
        "hobby": random.choice(hobbies),
        "district_id": d["district_id"],
        "lat": d["lat"],
        "lng": d["lng"]
    })

users_df = pd.DataFrame(users)
events = []

for i in range(200):
    club = random.choice(clubs)

    events.append({
        "event_id": i,
        "title": f"{club['hobby']} Event {i}",
        "category": club["hobby"],
        "club_id": club["club_id"],
        "city": club["city"],
        "lat": club["lat"] + random.uniform(-0.01, 0.01),
        "lng": club["lng"] + random.uniform(-0.01, 0.01)
    })

events_df = pd.DataFrame(events)
actions = ["view", "click", "save", "register"]

interactions = []

for _ in range(10000):
    user = users[random.randint(0, 999)]
    event = events[random.randint(0, 199)]

    score = 0

    # same hobby
    if user["hobby"] == event["category"]:
        score += 0.5

    # same city
    if user["city"] == event["city"]:
        score += 0.3

    action = random.choices(
        actions,
        weights=[
            0.5 - score,
            0.2 + score,
            0.2 + score,
            0.1 + score
        ]
    )[0]

    interactions.append({
        "user_id": user["user_id"],
        "event_id": event["event_id"],
        "action": action
    })

interactions_df = pd.DataFrame(interactions)

# Distance function(for later use)


def get_distance(u_lat, u_lng, e_lat, e_lng):
    return geodesic((u_lat, u_lng), (e_lat, e_lng)).km


users_df.to_csv("users.csv", index=False)
clubs_df.to_csv("clubs.csv", index=False)
events_df.to_csv("events.csv", index=False)
interactions_df.to_csv("interactions.csv", index=False)
clubs_df.to_csv("clubs.csv", index=False)
