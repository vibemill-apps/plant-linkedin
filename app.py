import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import uuid

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')

# --- In-memory data store (slop tier) ---
# Seed data based on source material
users_db = {}  # username -> { display_name, bio, avatar_url }
plants_db = {}  # plant_id -> { name, species, owner, title, location, skills, work_history, endorsements, recommendations, headline, photo_url }
posts_db = []  # list of { id, plant_id, author_name, content, timestamp, likes }
connections_db = {}  # plant_id -> set of connected plant_ids

# Seed default plants
default_plants = [
    {
        "id": "p1",
        "name": "Fernando",
        "species": "Boston Fern",
        "owner": "Alex",
        "title": "Senior Photosynthesizer",
        "location": "North-facing windowsill, Brooklyn",
        "headline": "Turning CO2 into O₂ since 2019 | 3 moves survived | Humidity champion",
        "skills": ["Photosynthesis", "Humidity tolerance", "Air purification"],
        "work_history": [
            "Survived 3 moves (2020-2023)",
            "Managed spider mite crisis (2021)",
            "Achieved 4 new fronds in Q2 (2022)"
        ],
        "endorsements": ["Photosynthesis: 5", "Humidity tolerance: 4"],
        "recommendations": ["Fernando is the most resilient plant I've ever owned. He bounced back from a near-death overwatering incident and now thrives. Highly recommend for any shelf."],
        "photo_url": ""
    },
    {
        "id": "p2",
        "name": "Cactina",
        "species": "Golden Barrel Cactus",
        "owner": "Jamie",
        "title": "Desert Operations Lead",
        "location": "South-facing desk, Austin",
        "headline": "Low-maintenance but high-impact | Drought resilience expert",
        "skills": ["Drought resistance", "Sunlight optimization", "Minimal watering"],
        "work_history": [
            "Survived 2-week vacation without water (2021)",
            "Bloomed 3 flowers in one season (2022)",
            "Repotted into terracotta (2023)"
        ],
        "endorsements": ["Drought resistance: 5", "Sunlight optimization: 3"],
        "recommendations": ["Cactina is a rockstar. She doesn't complain, doesn't need much, and always looks sharp. Perfect for busy owners."],
        "photo_url": ""
    },
    {
        "id": "p3",
        "name": "Monstera Maximus",
        "species": "Monstera Deliciosa",
        "owner": "Sam",
        "title": "Chief Leaf Expansion Officer",
        "location": "Living room corner, Seattle",
        "headline": "Scaling vertical spaces | Fenestration expert | Looking for a moss pole upgrade",
        "skills": ["Leaf fenestration", "Vertical climbing", "Air root development"],
        "work_history": [
            "Grew 7 new leaves in 2023",
            "Outgrew previous pot (2022)",
            "Developed first fenestrated leaf (2021)"
        ],
        "endorsements": ["Leaf fenestration: 5", "Vertical climbing: 4"],
        "recommendations": ["Monstera is a go-getter. Always reaching for the light. Highly motivated."],
        "photo_url": ""
    }
]

for p in default_plants:
    pid = p["id"]
    plants_db[pid] = p
    connections_db[pid] = set()

# Seed some connections
connections_db["p1"].add("p2")
connections_db["p2"].add("p1")
connections_db["p1"].add("p3")
connections_db["p3"].add("p1")

# Seed default posts
default_posts = [
    {"id": "post1", "plant_id": "p1", "author_name": "Fernando", "content": "Just unfurled a new frond! #GrowthJourney", "timestamp": "2024-01-15 09:32", "likes": 12},
    {"id": "post2", "plant_id": "p2", "author_name": "Cactina", "content": "Another day, another ray of sunshine. ☀️", "timestamp": "2024-01-14 14:15", "likes": 7},
    {"id": "post3", "plant_id": "p3", "author_name": "Monstera Maximus", "content": "Interviewing for a corner office with north-facing window. Wish me luck!", "timestamp": "2024-01-13 11:42", "likes": 24}
]
posts_db.extend(default_posts)

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html', posts=posts_db, plants=plants_db)

@app.route('/plant/<plant_id>')
def plant_profile(plant_id):
    plant = plants_db.get(plant_id)
    if not plant:
        flash('Plant not found.')
        return redirect(url_for('index'))
    connections = list(connections_db.get(plant_id, set()))
    connected_plants = [plants_db.get(cid) for cid in connections if plants_db.get(cid)]
    return render_template('plant_profile.html', plant=plant, connected_plants=connected_plants)

@app.route('/post/new', methods=['POST'])
def new_post():
    content = request.form.get('content', '').strip()
    plant_id = request.form.get('plant_id', '').strip()
    if not content or not plant_id:
        flash('Content and plant selection required.')
        return redirect(url_for('index'))
    plant = plants_db.get(plant_id)
    if not plant:
        flash('Invalid plant.')
        return redirect(url_for('index'))
    post = {
        'id': str(uuid.uuid4()),
        'plant_id': plant_id,
        'author_name': plant['name'],
        'content': content,
        'timestamp': 'just now',
        'likes': 0
    }
    posts_db.insert(0, post)  # newest first
    flash('Post published!')
    return redirect(url_for('index'))

@app.route('/like/<post_id>')
def like_post(post_id):
    for p in posts_db:
        if p['id'] == post_id:
            p['likes'] += 1
            break
    return redirect(url_for('index'))

@app.route('/search')
def search():
    q = request.args.get('q', '').strip()
    results = []
    if q:
        for pid, plant in plants_db.items():
            if q.lower() in plant['name'].lower() or q.lower() in plant['species'].lower() or q.lower() in plant['headline'].lower():
                results.append(plant)
    return render_template('search.html', query=q, results=results)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
