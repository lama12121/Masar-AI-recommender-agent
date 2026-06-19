from sklearn.metrics import ndcg_score
from collections import defaultdict
from xgboost import XGBRanker
import os
import joblib
import pandas as pd
import numpy as np

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from geopy.distance import geodesic
import os
os.makedirs("data2", exist_ok=True)
# =====================
# Setup
# =====================
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.makedirs("saved_models", exist_ok=True)

# =====================
# Load Data
# =====================
users = pd.read_csv("data2/users.csv")
events = pd.read_csv("data2/events.csv")
interactions = pd.read_csv("data2/interactions.csv")
clubs = pd.read_csv("data2/clubs.csv")

# =====================
# Model
# =====================
embedding_model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# =====================
# Text Features
# =====================
users["user_text"] = users["interest"].fillna(
    "") + " " + users["city"].fillna("")

events["event_text"] = (
    events["title"].fillna("") + " " +
    events["category"].fillna("") + " " +
    events["description"].fillna("") + " " +
    events["city"].fillna("")
)

user_emb = embedding_model.encode(
    users["user_text"].tolist(), show_progress_bar=True)
event_emb = embedding_model.encode(
    events["event_text"].tolist(), show_progress_bar=True)

user_map = dict(zip(users["user_id"], user_emb))
event_map = dict(zip(events["event_id"], event_emb))

# =====================
# Lookups
# =====================
user_lookup = users.set_index("user_id").to_dict("index")
event_lookup = events.set_index("event_id").to_dict("index")
club_lookup = clubs.set_index("club_id").to_dict("index")

# =====================
# Ranking Dataset
# =====================
X = []
y = []
groups = []

interactions = interactions.sort_values("user_id")

current_user = None
count = 0

for _, row in interactions.iterrows():

    user_id = row["user_id"]
    event_id = row["event_id"]

    if user_id not in user_map or event_id not in event_map:
        continue

    if current_user is None:
        current_user = user_id

    if user_id != current_user:
        groups.append(count)
        count = 0
        current_user = user_id

    count += 1

    u = user_lookup[user_id]
    e = event_lookup[event_id]

    semantic_score = cosine_similarity(
        [user_map[user_id]],
        [event_map[event_id]]
    )[0][0]

    distance_km = geodesic(
        (u["lat"], u["lng"]),
        (e["lat"], e["lng"])
    ).km

    distance_score = 1 / (1 + distance_km)

    interest_match = int(u["interest"] == e["category"])
    city_match = int(u["city"] == e["city"])

    popularity = interactions[interactions["event_id"] == event_id].shape[0]

    X.append([
        semantic_score,
        distance_score,
        interest_match,
        city_match,
        popularity
    ])

    y.append(row["label"])

groups.append(count)

X = np.array(X)
y = np.array(y)

# =====================
# Train Ranker
# =====================
model = XGBRanker(
    objective="rank:pairwise",
    n_estimators=300,
    learning_rate=0.05,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    eval_metric="ndcg",
    n_jobs=1
)

print("🚀 Training XGBoost Ranker...")
model.fit(X, y, group=groups)
print("✅ Training Finished")

# =====================
# Predictions (Evaluation)
# =====================
y_scores = model.predict(X)


# =====================
# SETTINGS
# =====================
K = 10

# =====================
# STORAGE
# =====================
user_scores = defaultdict(list)
user_labels = defaultdict(list)

# =====================
# BUILD SCORES FROM TRAIN DATA
# =====================
idx = 0

for _, row in interactions.iterrows():

    user_id = row["user_id"]

    if idx >= len(X):
        break

    user_scores[user_id].append(y_scores[idx])
    user_labels[user_id].append(y[idx])

    idx += 1

# =====================
# METRICS
# =====================
precision_list = []
recall_list = []
map_list = []
ndcg_list = []

for user_id in user_scores.keys():

    scores = np.array(user_scores[user_id])
    labels = np.array(user_labels[user_id])

    if len(scores) == 0:
        continue

    order = np.argsort(scores)[::-1]
    k_eff = min(K, len(scores))

    top = order[:k_eff]
    top_labels = labels[top]

    # Precision@K
    precision = np.sum(top_labels) / k_eff

    # Recall@K
    total_relevant = np.sum(labels)
    recall = np.sum(top_labels) / total_relevant if total_relevant > 0 else 0

    # MAP@K
    hits = 0
    ap = 0

    for i, idx2 in enumerate(order):
        if labels[idx2] == 1:
            hits += 1
            ap += hits / (i + 1)

    ap = ap / total_relevant if total_relevant > 0 else 0

    # NDCG@K (manual)
    discounts = np.log2(np.arange(2, k_eff + 2))
    dcg = np.sum(top_labels / discounts)
    idcg = np.sum(np.sort(labels)[::-1][:k_eff] / discounts)
    ndcg = dcg / idcg if idcg > 0 else 0

    precision_list.append(precision)
    recall_list.append(recall)
    map_list.append(ap)
    ndcg_list.append(ndcg)

# =====================
# FINAL REPORT
# =====================


def mean(x):
    return np.mean(x) if len(x) > 0 else 0


print("\n====================")
print("📊 MODEL EVALUATION")
print("====================")
print(f"Precision@10 : {mean(precision_list):.4f}")
print(f"Recall@10    : {mean(recall_list):.4f}")
print(f"MAP@10       : {mean(map_list):.4f}")
print(f"NDCG@10      : {mean(ndcg_list):.4f}") 

# SAVE MODEL
# =====================
joblib.dump(model, "saved_models/ranker.pkl")
joblib.dump(user_map, "saved_models/user_embeddings.pkl")
joblib.dump(event_map, "saved_models/event_embeddings.pkl")

print("✅ Model Saved")

