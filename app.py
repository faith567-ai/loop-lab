from collections import deque

from flask import Flask, jsonify, request

from loops import DEMOS, DemoError

app = Flask(__name__, static_folder="static", static_url_path="")
HISTORY = deque(maxlen=10)  # last 10 runs, newest first


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/demos")
def list_demos():
    public = ("title", "summary", "code", "fields")
    return jsonify([{"id": key, **{f: demo[f] for f in public}} for key, demo in DEMOS.items()])


@app.post("/api/run/<demo_id>")
def run_demo(demo_id):
    demo = DEMOS.get(demo_id)
    if demo is None:
        return jsonify(error=f"unknown demo '{demo_id}'"), 404
    params = request.get_json(silent=True) or {}
    try:
        result = demo["run"](params)
    except DemoError as err:
        return jsonify(error=str(err)), 400
    HISTORY.appendleft({"demo": demo["title"], "params": params, "iterations": len(result["steps"])})
    return jsonify(result)


@app.get("/api/history")
def history():
    return jsonify(list(HISTORY))


if __name__ == "__main__":
    app.run(debug=True)
