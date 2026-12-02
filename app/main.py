import os
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id SERIAL PRIMARY KEY,
            event_name VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cur.close()
    conn.close()

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("POSTGRES_DB", "devops"),
        user=os.getenv("POSTGRES_USER", "devops"),
        password=os.getenv("POSTGRES_PASSWORD", "devops")
    )

@app.route("/")
def home():
    return jsonify({
        "application": "DevOps Platform",
        "status": "running",
        "version": "1.0.0"
    })

@app.route("/health")
def health():
    try:
        conn = get_db_connection()
        conn.close()
        return jsonify({"status": "healthy", "database": "connected"})
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 503

@app.route("/events", methods=["GET"])
def get_events():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, event_name, created_at FROM events ORDER BY id DESC"
    )

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return jsonify([
        {
            "id": row[0],
            "event": row[1],
            "created_at": row[2].isoformat()
        }
        for row in rows
    ])


@app.route("/events/<event_name>", methods=["POST"])
def create_event(event_name):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO events (event_name) VALUES (%s) RETURNING id",
        (event_name,)
    )

    event_id = cur.fetchone()[0]

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({
        "id": event_id,
        "event": event_name,
        "status": "saved"
    }), 201

with app.app_context():
    init_db()
