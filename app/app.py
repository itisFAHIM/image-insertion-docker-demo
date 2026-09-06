import os
import sqlite3
from flask import Flask, request, render_template_string

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect(":memory:")
    c = conn.cursor()
    c.execute("CREATE TABLE users (id INT, username TEXT, secret TEXT)")
    c.execute("INSERT INTO users VALUES (1, 'admin', 'FLAG{MODSEC_SHIELD_DEFENSE}')")
    conn.commit()
    return conn

db_conn = init_db()

@app.route("/")
def home():
    return """
    <h2>Defensive Blue-Team Target App</h2>
    <ul>
      <li><b>Reflected XSS:</b> <code>/xss?name=&lt;script&gt;...</code></li>
      <li><b>Command Injection:</b> <code>/ping?ip=127.0.0.1;id</code></li>
      <li><b>SQL Injection:</b> <code>/search?user=admin' OR '1'='1</code></li>
    </ul>
    """

# 1. Reflected XSS: direct template interpolation without sanitization
@app.route("/xss")
def vuln_xss():
    name = request.args.get("name", "Guest")
    template = f"<h3>Hello {name}!</h3>"
    return render_template_string(template)

# 2. Command Injection: user input passed straight to a system shell
@app.route("/ping")
def vuln_cmd():
    ip = request.args.get("ip", "127.0.0.1")
    output = os.popen(f"ping -c 1 {ip}").read()
    return f"<pre>{output}</pre>"

# 3. SQLi: vulnerable string concatenation on an in-memory database
@app.route("/search")
def vuln_sqli():
    user = request.args.get("user", "")
    cursor = db_conn.cursor()
    query = f"SELECT username, secret FROM users WHERE username = '{user}'"
    try:
        cursor.execute(query)
        res = cursor.fetchall()
        return f"<h3>Results:</h3><pre>{res}</pre><p>Executed Query: <code>{query}</code></p>"
    except Exception as e:
        return f"Database Error: {str(e)}"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)