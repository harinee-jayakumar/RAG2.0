import sqlite3

DB_PATH = "logs.db"

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.execute("""
    CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
        query TEXT,
        answer TEXT,
        model TEXT,
        input_tokens INTEGER,
        output_tokens INTEGER,
        cost REAL,
        retrieval_latency REAL,
        latency REAL,
        top_score REAL,
        quality REAL
    )
    """)
    db.commit()
    return db

def log_request(r, quality=None):
    db = get_db()
    db.execute(
        "INSERT INTO requests (query, answer, model, input_tokens, output_tokens, cost, "
        "retrieval_latency, latency, top_score, quality) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (r["query"], r["answer"], r["model"], r["input_tokens"], r["output_tokens"],
         r["cost"], r["retrieval_latency"], r["latency"], r["top_score"], quality),
    )
    db.commit()
    db.close()
