
from flask import Flask, request, render_template_string, send_from_directory
from werkzeug.utils import secure_filename
from pathlib import Path
import subprocess
import uuid
import sys

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

BASE = Path(__file__).parent
UPLOADS = BASE / "uploads"
OUTPUTS = BASE / "outputs"

UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vocal Separator</title>
<style>
body {
  background: #10121b;
  color: white;
  font-family: Arial;
  text-align: center;
  padding: 25px;
}
.card {
  max-width: 430px;
  margin: 40px auto;
  padding: 25px;
  background: #202435;
  border-radius: 18px;
}
h1 { color: #b69cff; }
input, button {
  width: 100%;
  padding: 14px;
  margin-top: 18px;
  border-radius: 10px;
  box-sizing: border-box;
}
button {
  background: #8264db;
  color: white;
  border: 0;
  font-size: 17px;
}
a { color: #b69cff; }
.note { color: #bbb; font-size: 13px; }
</style>
</head>
<body>
<div class="card">
<h1>🎵 Vocal Separator</h1>
<p>افصل الغناء عن الموسيقى بالذكاء الاصطناعي</p>

<form action="/separate" method="post" enctype="multipart/form-data">
<input type="file" name="audio" accept=".mp3,.wav,.flac,.ogg,.m4a" required>
<button type="submit">ابدأ الفصل</button>
</form>

{% if message %}
<h3>{{ message }}</h3>
{% endif %}

{% if files %}
<h3>تم تجهيز الملفات!</h3>
{% for name, path in files %}
<p>{{ name }}</p>
<a href="{{ path }}">تحميل الملف</a>
{% endfor %}
{% endif %}

<p class="note">قد تستغرق المعالجة وقتاً حسب قوة الهاتف وطول الأغنية.</p>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE)

@app.route("/separate", methods=["POST"])
def separate():
    audio = request.files.get("audio")

    if not audio or not audio.filename:
        return render_template_string(PAGE, message="اختر ملفاً صوتياً أولاً")

    filename = secure_filename(audio.filename)

    if Path(filename).suffix.lower() not in {
        ".mp3", ".wav", ".flac", ".ogg", ".m4a"
    }:
        return render_template_string(PAGE, message="صيغة الملف غير مدعومة")

    job = uuid.uuid4().hex
    job_dir = UPLOADS / job
    out_dir = OUTPUTS / job
    job_dir.mkdir()
    out_dir.mkdir()

    input_file = job_dir / filename
    audio.save(input_file)

    command = [
        sys.executable, "-m", "demucs",
        "-n", "htdemucs",
        "--two-stems=vocals",
        "--out", str(out_dir),
        str(input_file)
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=3600
        )

        if result.returncode != 0:
            print(result.stderr)
            return render_template_string(
                PAGE, message="تعذرت المعالجة. تحقق من تثبيت Demucs."
            )

        song_name = Path(filename).stem
        result_dir = out_dir / "htdemucs" / song_name

        files = []
        for file_name, label in [
            ("vocals.wav", "🎤 الصوت البشري"),
            ("no_vocals.wav", "🎵 الموسيقى بدون غناء")
        ]:
            if (result_dir / file_name).exists():
                files.append((
                    label,
                    f"/download/{job}/{file_name}"
                ))

        if not files:
            return render_template_string(
                PAGE, message="لم يتم العثور على الملفات الناتجة."
            )

        return render_template_string(PAGE, files=files)

    except subprocess.TimeoutExpired:
        return render_template_string(PAGE, message="انتهى وقت المعالجة.")

@app.route("/download/<job>/<filename>")
def download(job, filename):
    if filename not in ("vocals.wav", "no_vocals.wav"):
        return "ملف غير مسموح", 404

    folder = OUTPUTS / job / "htdemucs"
    matches = list(folder.glob("*/" + filename))

    if not matches:
        return "الملف غير موجود", 404

    return send_from_directory(
        matches[0].parent, filename, as_attachment=True
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

