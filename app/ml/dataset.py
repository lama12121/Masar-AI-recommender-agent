import random
import pandas as pd

# =====================
# Cities
# =====================
cities = {
    "جدة": (21.5433, 39.1728),
    "الرياض": (24.7136, 46.6753),
    "الدمام": (26.4207, 50.0888),
    "الخبر": (26.2794, 50.2080)
}

# =====================
# Interests
# =====================
interests = [
    "التصوير",
    "الذكاء الاصطناعي",
    "البرمجة",
    "القراءة",
    "الرياضة",
    "السفر",
    "الطبخ",
    "التصميم",
    "الموسيقى",
    "الألعاب الإلكترونية",
    "الكتابة",
    "اللياقة البدنية",
    "الروبوتات",
    "العلوم",
    "الفنون",
    "الاستثمار",
    "ريادة الأعمال",
    "التسويق",
    "الأمن السيبراني",
    "علم البيانات",
    "التعليم",
    "الأزياء",
    "الهندسة المعمارية",
    "الفلك",
    "اللغات"
]

# =====================
# Districts
# =====================
districts = []

for city, (lat, lng) in cities.items():
    for i in range(10):
        districts.append({
            "district_id": f"{city}_ح{i}",
            "city": city,
            "lat": lat + random.uniform(-0.05, 0.05),
            "lng": lng + random.uniform(-0.05, 0.05)
        })

# =====================
# Clubs
# =====================
clubs = []

for i in range(50):
    city = random.choice(list(cities.keys()))
    interest = random.choice(interests)

    base_lat, base_lng = cities[city]

    clubs.append({
        "club_id": i,
        "club_name": f"نادي {interest}",
        "interest": interest,
        "city": city,
        "lat": base_lat + random.uniform(-0.03, 0.03),
        "lng": base_lng + random.uniform(-0.03, 0.03)
    })

# =====================
# Arabic Names
# =====================
first_names = [
    "محمد",
    "عبدالله",
    "خالد",
    "فهد",
    "سارة",
    "نورة",
    "ريم",
    "لينا",
    "علي",
    "عبدالرحمن",
    "تركي",
    "فيصل",
    "جود",
    "أريج",
    "مشاعل",
    "راكان",
    "شهد",
    "لمى",
    "نواف",
    "هند"
]

last_names = [
    "الشهري",
    "الغامدي",
    "العتيبي",
    "الحربي",
    "الزهراني",
    "السبيعي",
    "القحطاني",
    "المالكي",
    "الثقفي",
    "الجهني"
]


def generate_name():
    return f"{random.choice(first_names)} {random.choice(last_names)}"


# =====================
# Users
# =====================
users = []

for i in range(1000):
    district = random.choice(districts)

    users.append({
        "user_id": i,
        "name": generate_name(),
        "city": district["city"],
        "interest": random.choice(interests),
        "district_id": district["district_id"],
        "lat": district["lat"],
        "lng": district["lng"]
    })

# =====================
# Events
# =====================
events = []

for i in range(200):
    club = random.choice(clubs)

    title = f"فعالية {club['interest']} "

    description = (
        f"فعالية متخصصة في مجال {club['interest']} "
        f"تقام في مدينة {club['city']} "
        f"وينظمها {club['club_name']} "
        f"للمهتمين بتطوير مهاراتهم وتبادل الخبرات وبناء العلاقات."
    )

    events.append({
        "event_id": i,
        "title": title,
        "description": description,
        "category": club["interest"],
        "club_id": club["club_id"],
        "city": club["city"],
        "lat": club["lat"] + random.uniform(-0.01, 0.01),
        "lng": club["lng"] + random.uniform(-0.01, 0.01)
    })

# =====================
# Interactions
# =====================
actions = [
    "مشاهدة",
    "نقر",
    "حفظ",
    "تسجيل"
]

interactions = []

for _ in range(10000):

    user = random.choice(users)
    event = random.choice(events)

    score = 0

    if user["interest"] == event["category"]:
        score += 0.5

    if user["city"] == event["city"]:
        score += 0.3

    action = random.choices(
        actions,
        weights=[
            max(0.1, 0.5 - score),
            0.2 + score,
            0.2 + score,
            0.1 + score
        ]
    )[0]

    label = 1 if action == "تسجيل" else 0

    interactions.append({
        "user_id": user["user_id"],
        "event_id": event["event_id"],
        "action": action,
        "label": label
    })

# =====================
# Save Files
# =====================
pd.DataFrame(users).to_csv(
    "users.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(clubs).to_csv(
    "clubs.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(events).to_csv(
    "events.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(interactions).to_csv(
    "interactions.csv",
    index=False,
    encoding="utf-8-sig"
)

print("✅ تم إنشاء البيانات العربية بنجاح")
print("📁 data/users.csv")
print("📁 data/clubs.csv")
print("📁 data/events.csv")
print("📁 data/interactions.csv")
