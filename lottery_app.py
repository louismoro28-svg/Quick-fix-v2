
import os, json
from flask import Flask, request, jsonify

app = Flask(__name__)
DATA_DIR = "data"
API_KEY = os.getenv("API_KEY", "mysecretkey123")

SAMPLE_WEEKLY = {
    "report_data":[
        {"game":"NY win4","hits":12,"hit_rate":0.34},
        {"game":"NY play3","hits":9,"hit_rate":0.42},
        {"game":"Mega Millions","hits":1,"hit_rate":0.05},
        {"game":"Powerball","hits":2,"hit_rate":0.08}
    ]
}
SAMPLE_PRED = [
    {"game":"NY win4","hot_number":1,"mirror_number":6,"model_accuracy":0.71,
     "predictions":[{"combo":"1234","final_score":0.91},{"combo":"4321","final_score":0.77}]}
]
SAMPLE_BACKTEST = {
    "hit_data":[
        {"date":"2024-07-01","game":"NY win4","hits":3,"predictions":20,"hit_rate":15.0},
        {"date":"2024-07-02","game":"NY play3","hits":2,"predictions":20,"hit_rate":10.0},
        {"date":"2024-07-03","game":"Mega Millions","hits":0,"predictions":5,"hit_rate":0.0},
        {"date":"2024-07-04","game":"Powerball","hits":1,"predictions":5,"hit_rate":20.0}
    ]
}

def valid(): return request.args.get("key") == API_KEY
def auth_fail(): return jsonify({"error":"Unauthorized"}), 403

def load_json(path, fallback):
    try:
        if not os.path.exists(path): return fallback
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if data in (None, {}, [], ""): return fallback
            return data
    except Exception:
        return fallback

@app.route("/")
def home():
    return jsonify({"status":"ok","message":"Lottery API is running",
                    "endpoints":[
                        "/health",
                        "/glide_weekly_report?key=YOUR_KEY",
                        "/weekly_report_data?key=YOUR_KEY",
                        "/predictions_data?game=NY%20win4&key=YOUR_KEY",
                        "/glide_backtest?key=YOUR_KEY"
                    ]})

@app.route("/health")
def health():
    return jsonify({"status":"ok"})

@app.route("/glide_weekly_report")
def glide_weekly_report():
    if not valid(): return auth_fail()
    data = load_json(os.path.join(DATA_DIR,"weekly_report.json"), SAMPLE_WEEKLY)
    return jsonify(data.get("report_data", []))

@app.route("/weekly_report_data")
def weekly_report_data():
    if not valid(): return auth_fail()
    data = load_json(os.path.join(DATA_DIR,"weekly_report.json"), SAMPLE_WEEKLY)
    return jsonify(data)

@app.route("/predictions_data")
def predictions_data():
    if not valid(): return auth_fail()
    game = request.args.get("game","NY win4").replace(" ","_")
    data = load_json(os.path.join(DATA_DIR,f"{game}_predictions.json"), SAMPLE_PRED)
    return jsonify(data)

@app.route("/glide_backtest")
def glide_backtest():
    if not valid(): return auth_fail()
    data = load_json(os.path.join(DATA_DIR,"backtest.json"), SAMPLE_BACKTEST)
    return jsonify(data.get("hit_data", []))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
