from flask import Flask, request, send_file, render_template_string
import subprocess, os, uuid, werkzeug

app = Flask(__name__)
DOWNLOAD_DIR = "downloads"
COOKIES_DIR = "cookies"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(COOKIES_DIR, exist_ok=True)

HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<title>SkyBlue Downloader</title>
<style>
body {
    margin:0;
    font-family: Tahoma, Arial, sans-serif;
    height:100vh;
    background: url('/bg') no-repeat center center fixed;
    background-size: cover;
    display:flex;
    justify-content:center;
    align-items:center;
}
.overlay {
    background: rgba(255,255,255,0.85);
    padding:25px;
    border-radius:20px;
    width:360px;
    text-align:center;
    box-shadow:0 0 40px rgba(0,0,0,0.4);
}
h1 { color:#0a3d62; margin-bottom:10px; }
input, select, button {
    width:100%;
    padding:10px;
    margin-top:8px;
    border-radius:10px;
    border:1px solid #bcd;
    font-size:14px;
}
button {
    background: linear-gradient(135deg,#5ac8fa,#1b6fa5);
    color:white;
    border:none;
    cursor:pointer;
    font-weight:bold;
}
button:hover { opacity:0.9; }
.error { color:red; margin-top:10px; font-size:13px; }
.footer { margin-top:12px; font-size:12px; color:#6faadb; }
</style>
</head>
<body>
<div class="overlay">
  <h1>محرّك تنزيل الفيديو</h1>
  <form method="post" enctype="multipart/form-data">
    <input type="url" name="url" placeholder="أدخل الرابط هنا" required>
    <select name="format">
      <option value="mp4">MP4 فيديو</option>
      <option value="mkv">MKV فيديو</option>
      <option value="webm">WEBM فيديو</option>
      <option value="mp3">MP3 صوت</option>
    </select>
    <input type="file" name="cookies_file" accept=".txt">
    <button>تحميل</button>
  </form>
  {% if error %}
  <p class="error">{{error}}</p>
  {% endif %}
  <div class="footer">© SkyBlue 2025</div>
</div>
</body>
</html>
"""

# الخلفية JPG
@app.route("/bg")
def background():
    return send_file("background.jpg")

@app.route("/", methods=["GET","POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        fmt = request.form.get("format")
        cookies_path = None

        # معالجة رفع ملف الكوكيز
        if "cookies_file" in request.files:
            cookies_file = request.files["cookies_file"]
            if cookies_file.filename != "":
                filename = werkzeug.utils.secure_filename(cookies_file.filename)
                cookies_path = os.path.join(COOKIES_DIR, filename)
                cookies_file.save(cookies_path)

        if not url:
            return render_template_string(HTML, error="الرابط غير صالح")

        filename = str(uuid.uuid4())
        filepath = os.path.join(DOWNLOAD_DIR, filename + ".%(ext)s")

        cmd = ["yt-dlp", "-f", "bv*+ba/b", "-o", filepath]

        # إضافة الكوكيز إذا تم رفعها
        if cookies_path and os.path.exists(cookies_path):
            cmd += ["--cookies", cookies_path]

        if fmt == "mp3":
            cmd += ["-x", "--audio-format", "mp3"]
        else:
            cmd += ["--merge-output-format", fmt]

        cmd.append(url)

        try:
            subprocess.run(cmd, check=True)
            for f in os.listdir(DOWNLOAD_DIR):
                if f.startswith(filename):
                    return send_file(os.path.join(DOWNLOAD_DIR, f), as_attachment=True)
        except:
            return render_template_string(HTML, error="فشل التنزيل. ربما الفيديو يحتاج كوكيز أو تسجيل دخول.")

    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(debug=True)
