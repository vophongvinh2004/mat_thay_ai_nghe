from flask import Flask, request, jsonify, send_from_directory
import base64, cv2, numpy as np
import mediapipe as mp
import torch, soundfile as sf
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
from pydub import AudioSegment
from pathlib import Path
from threading import Lock

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIST = BASE_DIR.parent / "translation-frontend" / "dist"
TM_MODEL_DIR = BASE_DIR / "static" / "tm_model"

if FRONTEND_DIST.exists():
    app = Flask(__name__, static_folder=str(FRONTEND_DIST), static_url_path="")
else:
    app = Flask(__name__)

conversation_lock = Lock()
conversation_log = []

print("⏳ Load STT...")
model_name = "nguyenvulebinh/wav2vec2-base-vietnamese-250h"
processor = Wav2Vec2Processor.from_pretrained(model_name)
stt_model = Wav2Vec2ForCTC.from_pretrained(model_name)
print("✅ STT loaded!")

mp_holistic = mp.solutions.holistic
holistic = mp_holistic.Holistic(
    static_image_mode=False,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def extract_keypoints(results):
    pose = np.array([[lm.x, lm.y, lm.z] for lm in results.pose_landmarks.landmark]).flatten() if results.pose_landmarks else np.zeros(33*3)
    lh   = np.array([[lm.x, lm.y, lm.z] for lm in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21*3)
    rh   = np.array([[lm.x, lm.y, lm.z] for lm in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21*3)
    return np.concatenate([pose, lh, rh])

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if FRONTEND_DIST.exists():
        target = FRONTEND_DIST / path
        if path and target.exists():
            return send_from_directory(FRONTEND_DIST, path)
        return send_from_directory(FRONTEND_DIST, "index.html")
    return (
        "Frontend build chưa sẵn sàng. Vui lòng chạy `npm run build` trong thư mục translation-frontend.",
        503,
    )


@app.route("/static/tm_model/<path:filename>")
def serve_tm_model(filename):
    if not TM_MODEL_DIR.exists():
        return ("Thư mục tm_model chưa được cung cấp trên server.", 404)
    return send_from_directory(TM_MODEL_DIR, filename)

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["audio"]
    file.save("temp.webm")
    sound = AudioSegment.from_file("temp.webm", format="webm").set_frame_rate(16000).set_channels(1)
    sound.export("temp.wav", format="wav")
    speech, sr = sf.read("temp.wav")
    inputs = processor(speech, sampling_rate=16000, return_tensors="pt", padding=True)
    with torch.no_grad():
        logits = stt_model(inputs.input_values).logits
    pred_ids = torch.argmax(logits, dim=-1)
    text = processor.decode(pred_ids[0])
    return jsonify({"text": text.lower()})

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json.get("image", None)
        if not data:
            return jsonify({"error":"Missing image"}), 400
        img_b64 = data.split(",")[1] if "," in data else data
        nparr = np.frombuffer(base64.b64decode(img_b64), np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = holistic.process(frame_rgb)

        if not (results.pose_landmarks or results.left_hand_landmarks or results.right_hand_landmarks):
            return jsonify({"status":"no_keypoints"}),200

        keypoints = extract_keypoints(results)

        kp2d = [[keypoints[i], keypoints[i+1]] for i in range(0, len(keypoints), 3)]
        return jsonify({"keypoints": kp2d})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/conversation/reset", methods=["POST"])
def conversation_reset():
    with conversation_lock:
        conversation_log.clear()
    return jsonify({"status": "reset"})


@app.route("/conversation/fallback-message", methods=["POST"])
def conversation_fallback_message():
    payload = request.get_json(silent=True) or {}
    sender = payload.get("sender")
    content = payload.get("content", "").strip()

    if sender not in {"voice", "signer"}:
        return jsonify({"error": "sender must be 'voice' hoặc 'signer'"}), 400
    if not content:
        return jsonify({"error": "content không được rỗng"}), 400

    entry = {
        "sender": sender,
        "content": content,
    }
    with conversation_lock:
        conversation_log.append(entry)

    print(f"🗒️  Fallback message [{sender}]: {content}")
    return jsonify({"status": "stored"})

if __name__=="__main__":
    host = "127.0.0.1"
    port = 5000
    print(f"🚀 Server chạy tại http://{host}:{port}")
    app.run(host=host, port=port, debug=True)
