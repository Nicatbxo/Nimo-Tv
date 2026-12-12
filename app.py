import os
import json
import subprocess
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory, Response

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "channel_data.json")
HLS_DIR = os.path.join(BASE_DIR, "hls")
os.makedirs(HLS_DIR, exist_ok=True)

DEFAULT_DATA = {
    "channelName": "KANAL TV",
    "logoText": "KANAL TV",
    "logoUrl": "",
    "showClock": "yes",
    "epoch": int(datetime.now().timestamp() * 1000),
    "playlist": []
}


def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return dict(DEFAULT_DATA, playlist=[])
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = dict(DEFAULT_DATA)
        merged.update(data)
        if not isinstance(merged.get("playlist"), list):
            merged["playlist"] = []
        return merged
    except Exception:
        return dict(DEFAULT_DATA, playlist=[])


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def build_m3u8(data):
    playlist = data.get("playlist") or []
    if len(playlist) == 0:
        return "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-KANAL-STATUS:SINAY - YAYIM YOXDUR\n"
    lines = ["#EXTM3U", "#EXT-X-VERSION:3", "#EXT-X-TARGETDURATION:10800"]
    for idx, item in enumerate(playlist):
        dur = int(item.get("duration") or 60)
        title = str(item.get("title") or f"Video {idx + 1}").replace(",", " ").replace("\n", " ")
        url = str(item.get("url") or "").strip()
        if url:
            lines.append(f"#EXTINF:{dur},{title}")
            lines.append(url)
    if len(lines) == 3:
        return "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-KANAL-STATUS:SINAY - YAYIM YOXDUR\n"
    return "\n".join(lines) + "\n"


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/stream.m3u8")
def stream_m3u8():
    data = load_data()
    content = build_m3u8(data)
    return Response(
        content,
        mimetype="application/vnd.apple.mpegurl",
        headers={
            "Content-Disposition": "inline; filename=stream.m3u8",
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"
        }
    )


@app.route("/hls/<path:filename>")
def hls_files(filename):
    return send_from_directory(HLS_DIR, filename)


@app.route("/api/convert-hls", methods=["POST"])
def convert_hls():
    body = request.get_json(silent=True) or {}
    source = str(body.get("source") or "").strip()
    name = "".join(c for c in str(body.get("name") or "kanal") if c.isalnum() or c in ("_", "-")).strip() or "kanal"
    if not source:
        return jsonify({"ok": False, "error": "Mənbə video linki və ya fayl yolu boşdur."}), 400

    out_dir = os.path.join(HLS_DIR, name)
    os.makedirs(out_dir, exist_ok=True)
    out_m3u8 = os.path.join(out_dir, "index.m3u8")
    seg_pattern = os.path.join(out_dir, "seg%03d.ts")

    cmd = [
        "ffmpeg", "-y",
        "-i", source,
        "-c:v", "copy",
        "-c:a", "aac",
        "-f", "hls",
        "-hls_time", "6",
        "-hls_list_size", "0",
        "-hls_segment_filename", seg_pattern,
        out_m3u8
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    except FileNotFoundError:
        return jsonify({"ok": False, "error": "ffmpeg tapılmadı. Termux/serverdə pkg install ffmpeg quraşdır."}), 400
    except subprocess.CalledProcessError as e:
        return jsonify({"ok": False, "error": f"ffmpeg xətası: {e.stderr.decode('utf-8', errors='ignore')[-300:]}"}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

    base_url = request.host_url.rstrip("/")
    stream_url = f"{base_url}/hls/{name}/index.m3u8"
    return jsonify({"ok": True, "m3u8Url": stream_url})


@app.route("/api/state", methods=["GET"])
def get_state():
    data = load_data()
    data["m3u8Content"] = build_m3u8(data)
    return jsonify(data)


@app.route("/api/state", methods=["POST"])
def update_state():
    body = request.get_json(silent=True) or {}
    data = load_data()

    for key in ["channelName", "logoText", "logoUrl", "showClock"]:
        if key in body and isinstance(body[key], str):
            data[key] = body[key]

    if "epoch" in body:
        try:
            data["epoch"] = int(body["epoch"])
        except (ValueError, TypeError):
            pass

    if "playlist" in body and isinstance(body["playlist"], list):
        cleaned = []
        for idx, item in enumerate(body["playlist"]):
            if not isinstance(item, dict):
                continue
            url = str(item.get("url") or "").strip()
            if not url:
                continue
            title = str(item.get("title") or f"Video {idx + 1}").strip()
            try:
                dur = max(5, int(item.get("duration") or 60))
            except (ValueError, TypeError):
                dur = 60
            cleaned.append({
                "id": str(item.get("id") or f"v_{idx}_{dur}"),
                "title": title,
                "url": url,
                "duration": dur
            })
        data["playlist"] = cleaned

    save_data(data)
    data["m3u8Content"] = build_m3u8(data)
    return jsonify({"ok": True, "state": data})


@app.route("/api/clear", methods=["POST"])
def clear_stream():
    data = load_data()
    data["playlist"] = []
    save_data(data)
    return jsonify({"ok": True, "m3u8Content": build_m3u8(data)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
