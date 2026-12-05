import os
from flask import Flask, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from config.settings import MAX_CONTENT_LENGTH, ALLOWED_EXTENSIONS
from modules.agent import run_agent
from database.db import init_db, save_run, get_recent_runs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
# Vercel serverless instances have a writable /tmp directory, while the
# deployed project directory should be treated as read-only.
RUNTIME_DIR = os.path.join("/tmp", "chovietso") if os.environ.get("VERCEL") else os.path.join(BASE_DIR, "runtime")
UPLOAD_DIR = os.path.join(RUNTIME_DIR, "uploads")
OUTPUT_DIR = os.path.join(RUNTIME_DIR, "outputs")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.config["JSON_SORT_KEYS"] = False
init_db()

@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; img-src 'self' data:; connect-src 'self'; "
        "font-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'"
    )
    return response

def allowed_file(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.get("/")
def home():
    return send_from_directory(WEB_DIR, "index.html")

@app.get("/<path:filename>")
def web_files(filename):
    return send_from_directory(WEB_DIR, filename)

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "application": "Chợ Việt Số"})

@app.get("/api/history")
def history():
    return jsonify({"items": get_recent_runs()})

@app.post("/api/analyze")
def analyze():
    uploaded = request.files.getlist("files")
    if not uploaded or all(not f.filename for f in uploaded):
        return jsonify({"error": "Bạn hãy chọn ít nhất một tệp CSV."}), 400

    saved_paths = []
    display_names = []
    try:
        for file in uploaded:
            if not file.filename:
                continue
            safe_name = secure_filename(file.filename)
            if not safe_name or not allowed_file(safe_name):
                return jsonify({"error": "Chỉ chấp nhận tệp CSV có tên hợp lệ."}), 400
            # Use a generated local name to prevent path traversal and collisions.
            import uuid
            local_name = uuid.uuid4().hex + ".csv"
            path = os.path.join(UPLOAD_DIR, local_name)
            file.save(path)
            saved_paths.append(path)
            display_names.append(safe_name)

        result, output_files = run_agent(saved_paths, display_names, OUTPUT_DIR)
        run_id = save_run(display_names, result.get("summary", {}))
        result["run_id"] = run_id
        result["downloads"] = {
            key: "/api/download/" + os.path.basename(path)
            for key, path in output_files.items()
        }
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Analysis failed")
        return jsonify({"error": "Không thể xử lý dữ liệu. Hãy kiểm tra định dạng CSV và thử lại."}), 500
    finally:
        for path in saved_paths:
            try:
                os.remove(path)
            except OSError:
                pass

@app.get("/api/download/<name>")
def download(name):
    # Only allow files created in the output directory.
    safe_name = secure_filename(name)
    if safe_name != name or not name.endswith(".csv"):
        return jsonify({"error": "Tên tệp không hợp lệ."}), 400
    full_path = os.path.join(OUTPUT_DIR, name)
    if not os.path.isfile(full_path):
        return jsonify({"error": "Không tìm thấy tệp kết quả."}), 404
    return send_file(full_path, as_attachment=True, download_name=name, mimetype="text/csv")

@app.errorhandler(RequestEntityTooLarge)
def too_large(_error):
    return jsonify({"error": "Tổng dung lượng tải lên vượt quá giới hạn 20 MB."}), 413

if __name__ == "__main__":
    # Local development only. Do not enable debug mode on a public server.
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
