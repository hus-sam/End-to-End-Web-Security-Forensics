from flask import Flask, request, render_template_string, redirect, url_for
import os
import sqlite3

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'

# ============================================================
# DATABASE SETUP — SQL Injection (يُنشئ قاعدة بيانات بسيطة)
# ============================================================
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    c.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'supersecret')")
    c.execute("INSERT OR IGNORE INTO users VALUES (2, 'hussam', 'password123')")
    conn.commit()
    conn.close()

# ============================================================
# HOME PAGE — لوحة التحكم الرئيسية
# ============================================================
HOME_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>VulnApp — Masar Project</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Courier New', monospace;
      background: #0a0a0a;
      color: #e0e0e0;
      min-height: 100vh;
      padding: 40px 20px;
    }
    .container { max-width: 900px; margin: 0 auto; }
    h1 {
      color: #ff4444;
      font-size: 2rem;
      border-bottom: 2px solid #ff4444;
      padding-bottom: 10px;
      margin-bottom: 8px;
    }
    .subtitle {
      color: #888;
      font-size: 0.85rem;
      margin-bottom: 40px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 20px;
      margin-top: 20px;
    }
    .card {
      background: #111;
      border: 1px solid #222;
      border-radius: 8px;
      padding: 24px;
      text-align: center;
      transition: border-color 0.2s;
    }
    .card:hover { border-color: #ff4444; }
    .card .icon { font-size: 2.5rem; margin-bottom: 12px; }
    .card h3 { color: #ff4444; margin-bottom: 8px; font-size: 1rem; }
    .card p { color: #666; font-size: 0.8rem; margin-bottom: 16px; }
    .card a {
      display: inline-block;
      background: #ff4444;
      color: #fff;
      padding: 8px 20px;
      border-radius: 4px;
      text-decoration: none;
      font-size: 0.85rem;
    }
    .card a:hover { background: #cc0000; }
    .warning {
      background: #1a0000;
      border: 1px solid #440000;
      border-radius: 6px;
      padding: 12px 16px;
      color: #ff6666;
      font-size: 0.8rem;
      margin-bottom: 30px;
    }
    .badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 3px;
      font-size: 0.7rem;
      margin-top: 4px;
    }
    .badge.critical { background: #ff0000; color: #fff; }
    .badge.high { background: #ff6600; color: #fff; }
    .badge.medium { background: #ffaa00; color: #000; }
  </style>
</head>
<body>
  <div class="container">
    <h1>⚠️ VulnApp</h1>
    <p class="subtitle">Masar V10 Final Project — بيئة اختبار عمدًا مكسورة</p>

    <div class="warning">
      ⚠️ هذا التطبيق يحتوي على ثغرات أمنية متعمدة لأغراض تعليمية فقط.
      لا تستخدمه في بيئة إنتاج أبدًا.
    </div>

    <div class="grid">

      <div class="card">
        <div class="icon">💉</div>
        <h3>OS Command Injection</h3>
        <span class="badge critical">Critical</span>
        <p style="margin-top:10px">تنفيذ أوامر النظام عبر مدخل المستخدم</p>
        <a href="/ping">فتح</a>
      </div>

      <div class="card">
        <div class="icon">📜</div>
        <h3>Cross-Site Scripting</h3>
        <span class="badge high">High</span>
        <p style="margin-top:10px">حقن JavaScript في صفحة الترحيب</p>
        <a href="/hello">فتح</a>
      </div>

      <div class="card">
        <div class="icon">📁</div>
        <h3>File Upload</h3>
        <span class="badge critical">Critical</span>
        <p style="margin-top:10px">رفع أي ملف بما فيه PHP Webshell</p>
        <a href="/upload">فتح</a>
      </div>

      <div class="card">
        <div class="icon">🗄️</div>
        <h3>SQL Injection</h3>
        <span class="badge high">High</span>
        <p style="margin-top:10px">استعلامات مباشرة بدون Prepared Statements</p>
        <a href="/login">فتح</a>
      </div>

    </div>
  </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HOME_TEMPLATE)


# ============================================================
# ثغرة 1: OS Command Injection
# الثغرة: يتم دمج المدخل مباشرة مع أمر النظام
# الاستغلال: ?host=127.0.0.1; whoami
# ============================================================
PING_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>Ping Tool — OS Command Injection</title>
  <style>
    body { font-family: 'Courier New', monospace; background:#0a0a0a; color:#e0e0e0; padding:40px; }
    h2 { color:#ff4444; margin-bottom:6px; }
    .vuln-label { color:#888; font-size:0.8rem; margin-bottom:30px; display:block; }
    input[type=text] {
      background:#111; border:1px solid #333; color:#e0e0e0;
      padding:10px 14px; border-radius:4px; width:300px; font-family:monospace;
    }
    button {
      background:#ff4444; color:#fff; border:none;
      padding:10px 22px; border-radius:4px; cursor:pointer; margin-right:8px;
    }
    pre {
      background:#111; border:1px solid #222; border-radius:6px;
      padding:16px; margin-top:20px; white-space:pre-wrap; color:#00ff88;
    }
    a { color:#ff4444; font-size:0.85rem; }
  </style>
</head>
<body>
  <h2>💉 Ping Tool</h2>
  <span class="vuln-label">ثغرة: OS Command Injection — CVE Class: CWE-78</span>
  <form method="GET" action="/ping">
    <input type="text" name="host" placeholder="أدخل IP أو hostname" value="{{ host }}">
    <button type="submit">Ping</button>
  </form>
  {% if output %}
  <pre>{{ output }}</pre>
  {% endif %}
  <br><a href="/">← العودة</a>
</body>
</html>
"""

@app.route('/ping')
def ping():
    host = request.args.get('host', '')
    output = None
    if host:
        # ⚠️ VULNERABLE: مدخل المستخدم يُدمج مباشرة في أمر النظام
        command = "ping -c 1 " + host
        output = os.popen(command).read()
    return render_template_string(PING_TEMPLATE, host=host, output=output)


# ============================================================
# ثغرة 2: Cross-Site Scripting (XSS)
# الثغرة: render_template_string بدون escape
# الاستغلال: ?name=<script>alert('XSS')</script>
# ============================================================
HELLO_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>Hello — XSS</title>
  <style>
    body { font-family:'Courier New',monospace; background:#0a0a0a; color:#e0e0e0; padding:40px; }
    h2 { color:#ff4444; margin-bottom:6px; }
    .vuln-label { color:#888; font-size:0.8rem; margin-bottom:30px; display:block; }
    input[type=text] {
      background:#111; border:1px solid #333; color:#e0e0e0;
      padding:10px 14px; border-radius:4px; width:300px; font-family:monospace;
    }
    button {
      background:#ff4444; color:#fff; border:none;
      padding:10px 22px; border-radius:4px; cursor:pointer;
    }
    .result {
      background:#111; border:1px solid #222; border-radius:6px;
      padding:20px; margin-top:20px;
    }
    a { color:#ff4444; font-size:0.85rem; }
  </style>
</head>
<body>
  <h2>📜 صفحة الترحيب</h2>
  <span class="vuln-label">ثغرة: Reflected XSS — CVE Class: CWE-79</span>
  <form method="GET" action="/hello">
    <input type="text" name="name" placeholder="أدخل اسمك" value="{{ raw_name }}">
    <button type="submit">إرسال</button>
  </form>
  {% if name %}
  <div class="result">{{ name }}</div>
  {% endif %}
  <br><a href="/">← العودة</a>
</body>
</html>
"""

@app.route('/hello')
def hello():
    name = request.args.get('name', '')
    # ⚠️ VULNERABLE: render_template_string يُفسر HTML/JS مباشرة
    output = f"<h1>Hello {name}</h1>" if name else ""
    return render_template_string(HELLO_TEMPLATE + output, raw_name=name, name="")


# ============================================================
# ثغرة 3: File Upload (Unrestricted)
# الثغرة: لا يوجد فلترة على نوع الملف
# الاستغلال: رفع shell.php ثم تنفيذه عبر /uploads/shell.php
# ============================================================
UPLOAD_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>File Upload — Vulnerable</title>
  <style>
    body { font-family:'Courier New',monospace; background:#0a0a0a; color:#e0e0e0; padding:40px; }
    h2 { color:#ff4444; margin-bottom:6px; }
    .vuln-label { color:#888; font-size:0.8rem; margin-bottom:30px; display:block; }
    .upload-box {
      background:#111; border:2px dashed #333; border-radius:8px;
      padding:30px; text-align:center; margin-bottom:20px;
    }
    input[type=file] { color:#e0e0e0; margin-bottom:16px; }
    button {
      background:#ff4444; color:#fff; border:none;
      padding:10px 28px; border-radius:4px; cursor:pointer;
    }
    .success { color:#00ff88; background:#001a00; border:1px solid #004400; border-radius:4px; padding:10px; margin-top:16px; }
    .hint { color:#666; font-size:0.78rem; margin-top:20px; }
    a { color:#ff4444; font-size:0.85rem; }
  </style>
</head>
<body>
  <h2>📁 رفع الملفات</h2>
  <span class="vuln-label">ثغرة: Unrestricted File Upload — CVE Class: CWE-434</span>
  <div class="upload-box">
    <form method="POST" action="/upload" enctype="multipart/form-data">
      <input type="file" name="file"><br>
      <button type="submit">رفع الملف</button>
    </form>
    {% if message %}
    <div class="success">{{ message }}</div>
    {% endif %}
  </div>
  <p class="hint">⚠️ لا يوجد فلترة على نوع الملف — يمكن رفع .php أو .py أو أي webshell</p>
  <br><a href="/">← العودة</a>
</body>
</html>
"""

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    message = None
    if request.method == 'POST':
        if 'file' not in request.files:
            message = "لم يتم اختيار ملف"
        else:
            file = request.files['file']
            if file.filename == '':
                message = "الملف بدون اسم"
            else:
                # ⚠️ VULNERABLE: يحفظ الملف مباشرة بدون أي فحص للنوع
                filepath = os.path.join(UPLOAD_FOLDER, file.filename)
                file.save(filepath)
                message = f"✅ تم رفع الملف بنجاح: {file.filename}"
    return render_template_string(UPLOAD_TEMPLATE, message=message)


# ============================================================
# ثغرة 4: SQL Injection (Extra Points)
# الثغرة: استعلام مباشر بدون Prepared Statements
# الاستغلال: username: admin'-- | أو: ' OR '1'='1
# ============================================================
LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>Login — SQL Injection</title>
  <style>
    body { font-family:'Courier New',monospace; background:#0a0a0a; color:#e0e0e0; padding:40px; }
    h2 { color:#ff4444; margin-bottom:6px; }
    .vuln-label { color:#888; font-size:0.8rem; margin-bottom:30px; display:block; }
    .login-box {
      background:#111; border:1px solid #222; border-radius:8px; padding:30px;
      max-width:380px;
    }
    label { display:block; color:#888; font-size:0.8rem; margin-bottom:4px; margin-top:16px; }
    input[type=text], input[type=password] {
      background:#0a0a0a; border:1px solid #333; color:#e0e0e0;
      padding:10px 14px; border-radius:4px; width:100%; font-family:monospace;
    }
    button {
      background:#ff4444; color:#fff; border:none;
      padding:10px 28px; border-radius:4px; cursor:pointer; margin-top:20px; width:100%;
    }
    .success { color:#00ff88; margin-top:14px; }
    .fail { color:#ff4444; margin-top:14px; }
    .hint { color:#444; font-size:0.75rem; margin-top:20px; }
    a { color:#ff4444; font-size:0.85rem; }
  </style>
</head>
<body>
  <h2>🗄️ تسجيل الدخول</h2>
  <span class="vuln-label">ثغرة: SQL Injection — CVE Class: CWE-89</span>
  <div class="login-box">
    <form method="POST" action="/login">
      <label>اسم المستخدم</label>
      <input type="text" name="username" placeholder="admin">
      <label>كلمة المرور</label>
      <input type="password" name="password" placeholder="password">
      <button type="submit">دخول</button>
    </form>
    {% if result %}
      <p class="{{ result_class }}">{{ result }}</p>
    {% endif %}
    <p class="hint">
      جرب: admin'-- أو: ' OR '1'='1
    </p>
  </div>
  <br><a href="/">← العودة</a>
</body>
</html>
"""

@app.route('/login', methods=['GET', 'POST'])
def login():
    result = None
    result_class = ""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        # ⚠️ VULNERABLE: String concatenation مباشرة — SQL Injection
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        try:
            c.execute(query)
            user = c.fetchone()
            if user:
                result = f"✅ مرحباً {user[1]}! تم تسجيل الدخول بنجاح."
                result_class = "success"
            else:
                result = "❌ اسم المستخدم أو كلمة المرور غير صحيحة."
                result_class = "fail"
        except Exception as e:
            result = f"خطأ في الاستعلام: {str(e)}"
            result_class = "fail"
        conn.close()
    return render_template_string(LOGIN_TEMPLATE, result=result, result_class=result_class)


# ============================================================
# ENTRY POINT
# ============================================================
if __name__ == '__main__':
    # إنشاء مجلد الرفع وقاعدة البيانات إن لم تكن موجودة
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)