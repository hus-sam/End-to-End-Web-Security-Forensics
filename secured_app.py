from flask import Flask, request, render_template_string, redirect, url_for
import os
import sqlite3
import subprocess
from markupsafe import escape
from werkzeug.utils import secure_filename

app = Flask(__name__)

# إعدادات المجلد المسموح بالرفع إليه وأنواع الملفات
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'txt'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============================================================
# DATABASE SETUP — SAFE VERSION (Prepared Statements)
# ============================================================
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    # ملاحظة: في الإنتاج الحقيقي، يجب تخزين كلمة المرور مشفرة (Hashed) وليس نصاً صريحاً
    c.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'supersecret')")
    c.execute("INSERT OR IGNORE INTO users VALUES (2, 'hussam', 'password123')")
    conn.commit()
    conn.close()

# ============================================================
# HOME PAGE — قالب اللوحة الرئيسي (بقي كما هو للتنسيق)
# ============================================================
HOME_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>SafeApp — Secure Version</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Courier New', monospace; background: #0a0a0a; color: #e0e0e0; padding: 40px 20px; }
    .container { max-width: 900px; margin: 0 auto; }
    h1 { color: #00ff88; font-size: 2rem; border-bottom: 2px solid #00ff88; padding-bottom: 10px; margin-bottom: 40px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }
    .card { background: #111; border: 1px solid #222; border-radius: 8px; padding: 24px; text-align: center; }
    .card h3 { color: #00ff88; margin-bottom: 8px; }
    .card a { display: inline-block; background: #00ff88; color: #000; padding: 8px 20px; border-radius: 4px; text-decoration: none; font-weight: bold; }
    .badge { display: inline-block; padding: 2px 8px; border-radius: 3px; font-size: 0.7rem; background: #004400; color: #00ff88; }
  </style>
</head>
<body>
  <div class="container">
    <h1>🛡️ SafeApp (Secure Version)</h1>
    <div class="grid">
      <div class="card"><h3>Command Injection</h3><span class="badge">Fixed</span><p>عبر Subprocess</p><br><a href="/ping">فتح</a></div>
      <div class="card"><h3>XSS</h3><span class="badge">Fixed</span><p>عبر Auto-escaping</p><br><a href="/hello">فتح</a></div>
      <div class="card"><h3>File Upload</h3><span class="badge">Fixed</span><p>فلترة النوع والاسم</p><br><a href="/upload">فتح</a></div>
      <div class="card"><h3>SQL Injection</h3><span class="badge">Fixed</span><p>استعلامات مجهزة</p><br><a href="/login">فتح</a></div>
    </div>
  </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HOME_TEMPLATE)

# ============================================================
# الحل 1: منع OS Command Injection
# الحل: استخدام subprocess.run مع قائمة المعاملات لرفض دمج الأوامر
# ============================================================
@app.route('/ping')
def ping():
    host = request.args.get('host', '')
    output = None
    if host:
        try:
            # ✅ SAFE: يتم تمرير المعاملات كقائمة، مما يمنع تنفيذ أوامر إضافية مثل ; whoami
            result = subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, timeout=5)
            output = result.stdout if result.returncode == 0 else result.stderr
        except Exception as e:
            output = f"خطأ في التنفيذ: {str(e)}"
    return render_template_string("""
        <h2>🛡️ Safe Ping Tool</h2>
        <form><input type="text" name="host" value="{{host}}"><button>Ping</button></form>
        <pre>{{output}}</pre><br><a href="/">← عودة</a>
    """, host=escape(host), output=escape(output))

# ============================================================
# الحل 2: منع XSS
# الحل: استخدام دالة escape() لمنع المتصفح من تنفيذ الأكواد المحقونة
# ============================================================
@app.route('/hello')
def hello():
    name = request.args.get('name', '')
    # ✅ SAFE: استخدام escape يحول <script> إلى نص عادي غير قابل للتنفيذ
    safe_name = escape(name)
    output = f"<h1>Hello {safe_name}</h1>" if name else ""
    return render_template_string("""
        <h2>🛡️ Safe Welcome</h2>
        <form><input type="text" name="name"><button>Send</button></form>
        <div>{{output | safe}}</div><br><a href="/">← عودة</a>
    """, output=output)

# ============================================================
# الحل 3: منع Unrestricted File Upload
# الحل: فحص الامتداد + تأمين اسم الملف + منع التنفيذ
# ============================================================
@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    message = None
    if request.method == 'POST':
        file = request.files.get('file')
        if file and allowed_file(file.filename):
            # ✅ SAFE: تأمين اسم الملف لمنع Path Traversal وفحص النوع
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            message = f"✅ تم رفع الملف بأمان: {filename}"
        else:
            message = "❌ نوع الملف غير مسموح به!"
    return render_template_string("""
        <h2>🛡️ Secure Upload</h2>
        <form method="POST" enctype="multipart/form-data"><input type="file" name="file"><button>Upload</button></form>
        <p>{{message}}</p><br><a href="/">← عودة</a>
    """, message=message)

# ============================================================
# الحل 4: منع SQL Injection
# الحل: استخدام Prepared Statements (علامة الاستفهام ?)
# ============================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    result = None
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        # ✅ SAFE: استخدام ? يخبر قاعدة البيانات أن هذه قيم نصية وليست جزءاً من الأمر
        query = "SELECT * FROM users WHERE username=? AND password=?"
        c.execute(query, (username, password))
        user = c.fetchone()
        result = "✅ دخول ناجح" if user else "❌ فشل الدخول"
        conn.close()
    return render_template_string("""
        <h2>🛡️ Secure Login</h2>
        <form method="POST">
            User: <input type="text" name="username"><br>
            Pass: <input type="password" name="password"><br>
            <button>Login</button>
        </form>
        <p>{{result}}</p><br><a href="/">← عودة</a>
    """, result=result)

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    init_db()
    # ✅ SAFE: إيقاف debug=True في الإنتاج يمنع كشف معلومات الخادم عند الخطأ
    app.run(host='0.0.0.0', port=5000, debug=False)