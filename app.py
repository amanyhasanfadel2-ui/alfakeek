import os
import sqlite3
import requests
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
DB_PATH = "alfakeek.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY AUTOINCREMENT, model TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, reply TEXT)"
    )
    conn.commit()
    conn.close()

def call_ai(model, prompt):
    if model == "openai":
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            return "OPENAI_API_KEY غير مضبوط في Railway."
        r = requests.post(
            "https://api.openai.com/v1/responses",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": "gpt-4o-mini", "input": prompt},
            timeout=30,
        )
        data = r.json()
        return data.get("output_text") or str(data)

    if model == "gemini":
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            return "GEMINI_API_KEY غير مضبوط في Railway."
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
        r = requests.post(
            url,
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        data = r.json()
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            return str(data)

    if model == "claude":
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            return "ANTHROPIC_API_KEY غير مضبوط في Railway."
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-3-5-haiku-latest",
                "max_tokens": 512,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=30,
        )
        data = r.json()
        try:
            return data["content"][0]["text"]
        except Exception:
            return str(data)

    return "موديل غير معروف."

HTML = """
<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <title>الفكيك</title>
  <style>
    body { font-family: Tahoma, Arial, sans-serif; max-width: 760px; margin: 30px auto; padding: 0 16px; }
    select, input, textarea { width: 100%; padding: 10px; margin: 8px 0; box-sizing: border-box; }
    button { padding: 10px 18px; cursor: pointer; }
    .card { border: 1px solid #ddd; padding: 12px; margin-top: 14px; border-radius: 6px; }
    .reply { background: #f5f5f5; padding: 10px; border-radius: 6px; margin-top: 8px; white-space: pre-wrap; }
  </style>
</head>
<body>
  <h1>الفكيك</h1>
  <form method="post" action="/add">
    <select name="model">
      <option value="gemini">Gemini</option>
      <option value="openai">ChatGPT (OpenAI)</option>
      <option value="claude">Claude (Anthropic)</option>
    </select>
    <input name="title" placeholder="العنوان" required>
    <textarea name="body" rows="4" placeholder="اكتب سؤالك أو فكرتك..." required></textarea>
    <button type="submit">إرسال وحفظ</button>
  </form>
  {% for p in posts %}
    <div class="card">
      <small>{{ p[1] }}</small>
      <h3>{{ p[2] }}</h3>
      <p>{{ p[3] }}</p>
      {% if p[4] %}<div class="reply">{{ p[4] }}</div>{% endif %}
    </div>
  {% endfor %}
</body>
</html>
"""

@app.route("/")
def index():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    posts = conn.execute("SELECT id, model, title, body, reply FROM posts ORDER BY id DESC").fetchall()
    conn.close()
    return render_template_string(HTML, posts=posts)

@app.route("/add", methods=["POST"])
def add():
    init_db()
    model = request.form.get("model", "gemini").strip()
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if title and body:
        reply = call_ai(model, f"{title}\n{body}")
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO posts (model, title, body, reply) VALUES (?, ?, ?, ?)",
            (model, title, body, reply),
        )
        conn.commit()
        conn.close()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
