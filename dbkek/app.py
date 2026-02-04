from flask import Flask, request, jsonify, render_template
from db import get_db, init_db
app = Flask(__name__) 
init_db()
perfumes = [
    {
        "id": 1,
        "name": "Episode 23",
        "brand": "Siberian Wellness",
        "category": "для него",
        "description": "Описание аромата",
        "notes": {
            "top": "бергамот",
            "heart": "жасмин",
            "base": "мускус"
        },
        "photo": "photo_2026-01-28_15-39-55.jpg"
    }
]
@app.route("/visit")
def visit():
    tg_id = request.args.get("tg_id")
    log_event(tg_id, "visit")
    return "OK"
@app.route("/catalog")
def catalog():
    tg_id = request.args.get("tg_id")
    log_event(tg_id, "catalog")
    return render_template("catalog.html", perfumes=perfumes)
@app.route("/card/<int:card_id>")
def card(card_id):
    tg_id = request.args.get("tg_id")
    log_event(tg_id, "card", card_id)

    perfume = next(p for p in perfumes if p["id"] == card_id)
    return render_template("card.html", perfume=perfume)
@app.route("/admin")
def admin():
    db = get_db()
    c = db.cursor()

    c.execute("""
        SELECT event_type, COUNT(*) 
        FROM events
        GROUP BY event_type
    """)

    stats = {row[0]: row[1] for row in c.fetchall()}
    return render_template("admin.html", stats=stats)
@app.route("/api/telegram/auth", methods=["POST"])
def telegram_auth():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    tg_id = data.get("tg_id")
    username = data.get("username")

    if not tg_id:
        return jsonify({"error": "tg_id required"}), 400

    db = get_db()
    c = db.cursor()

    c.execute(
        "INSERT OR IGNORE INTO users (tg_user_id) VALUES (?)",
        (tg_id,)
    )

    db.commit()

    return jsonify({
        "status": "ok",
        "tg_id": tg_id,
        "username": username
    })
@app.route("/api/track", methods=["POST"])
def track_event():
    data = request.get_json(silent=True)

    telegram_id = data.get("telegram_id")
    event = data.get("event")
    value = data.get("value", "")

    if not telegram_id or not event:
        return jsonify({"error": "invalid data"}), 400

    db = get_db()
    c = db.cursor()

    c.execute(
        "INSERT INTO events (tg_user_id, event_type, object_id) VALUES (?, ?, ?)",
        (telegram_id, event, value)
    )
    db.commit()

    return jsonify({"status": "ok"})

@app.route("/api/stats")
def api_stats():
    db = get_db()
    c = db.cursor()

    c.execute("""
        SELECT event_type, COUNT(*) 
        FROM events
        GROUP BY event_type
    """)

    return jsonify({row[0]: row[1] for row in c.fetchall()})
def log_event(tg_user_id, event_type, object_id=None):
    db = get_db()
    c = db.cursor()

    c.execute(
        "INSERT OR IGNORE INTO users (tg_user_id) VALUES (?)",
        (tg_user_id,)
    )

    c.execute(
        "INSERT INTO events (tg_user_id, event_type, object_id) VALUES (?, ?, ?)",
        (tg_user_id, event_type, object_id)
    )

    db.commit()
if __name__ == "__main__":
    app.run(debug=True)
