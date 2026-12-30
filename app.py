import os
import sqlite3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
DB_PATH = "alfakeek.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, body TEXT NOT NULL)"
    )
    conn.commit()
    conn.close()

HTML = """
<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <title>الفكيك</title>
  <style>
    body { font-family: Tahoma, Arial, sans-serif; max-width: 720px; margin: 30px auto; padding: 0 16px; }
    input, textarea { width: 100%; padding: 10px; margin: 8px 0; box-sizing: border-box; }
    button { padding: 10px 18px; cursor: pointer; }
    .card { border: 1px solid #ddd; padding: 12px; margin-top: 14px; border-radius: 6px; }
  </style>
</head>
<body>
  <h1>الفكيك</h1>
  <form method="post" action="/add">
    <input name="title" placeholder="العنوان" required>
    <textarea name="body" rows="4" placeholder="المحتوى أو الفكرة..." required></textarea>
    <button type="submit">نشر</button>
  </form>
  {% for p in posts %}
    <div class="card">
      <h3>{{ p[1] }}</h3>
      <p>{{ p[2] }}</p>
    </div>
  {% endfor %}
</body>
</html>
"""

@app.route("/")
def index():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    posts = conn.execute("SELECT id, title, body FROM posts ORDER BY id DESC").fetchall()
    conn.close()
    return render_template_string(HTML, posts=posts)

@app.route("/add", methods=["POST"])
def add():
    init_db()
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if title and body:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO posts (title, body) VALUES (?, ?)", (title, body))
        conn.commit()
        conn.close()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
