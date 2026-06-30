import uuid
from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from detector_llm import detect_llm
from detector_stylometric import detect_stylometric
from scorer import score
from labels import make_label
from audit import write_entry, read_entries

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://",
)

# Simple in-memory store of submissions, keyed by content_id.
# (A real system would use a database; fine for this project.)
SUBMISSIONS = {}


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/submit", methods=["POST"])
@limiter.limit("10 per minute;100 per day")
def submit():
    data = request.get_json(silent=True) or {}
    text = data.get("text")
    creator_id = data.get("creator_id")

    if not text or not creator_id:
        return jsonify({"error": "Both 'text' and 'creator_id' are required."}), 400

    llm_result = detect_llm(text)
    llm_score = llm_result["ai_prob"]

    stylo_result = detect_stylometric(text)
    stylo_score = stylo_result["ai_prob"]

    result = score(llm_score, stylo_score)
    label = make_label(result["attribution"])

    content_id = str(uuid.uuid4())

    # Save the submission so an appeal can find it later.
    SUBMISSIONS[content_id] = {
        "content_id": content_id,
        "creator_id": creator_id,
        "attribution": result["attribution"],
        "confidence": result["confidence"],
        "ai_prob": result["ai_prob"],
        "llm_score": llm_score,
        "stylometric_score": stylo_score,
        "status": "classified",
    }

    write_entry({
        "content_id": content_id,
        "creator_id": creator_id,
        "attribution": result["attribution"],
        "confidence": result["confidence"],
        "ai_prob": result["ai_prob"],
        "llm_score": llm_score,
        "stylometric_score": stylo_score,
        "status": "classified",
    })

    return jsonify({
        "content_id": content_id,
        "creator_id": creator_id,
        "attribution": result["attribution"],
        "confidence": result["confidence"],
        "ai_prob": result["ai_prob"],
        "signals": {"llm": llm_score, "stylometric": stylo_score},
        "llm_rationale": llm_result["rationale"],
        "stylometric_metrics": stylo_result["metrics"],
        "label": label,
    })


@app.route("/appeal", methods=["POST"])
def appeal():
    data = request.get_json(silent=True) or {}
    content_id = data.get("content_id")
    reasoning = data.get("creator_reasoning")

    if not content_id or not reasoning:
        return jsonify({"error": "Both 'content_id' and 'creator_reasoning' are required."}), 400

    record = SUBMISSIONS.get(content_id)
    if not record:
        return jsonify({"error": "No submission found with that content_id."}), 404

    # Update status to under review.
    record["status"] = "under_review"

    # Log the appeal alongside the original decision.
    write_entry({
        "content_id": content_id,
        "creator_id": record["creator_id"],
        "attribution": record["attribution"],
        "confidence": record["confidence"],
        "ai_prob": record["ai_prob"],
        "llm_score": record["llm_score"],
        "stylometric_score": record["stylometric_score"],
        "status": "under_review",
        "appeal_reasoning": reasoning,
    })

    return jsonify({
        "content_id": content_id,
        "status": "under_review",
        "message": "Your appeal has been received and the content is now under review.",
    })


@app.route("/log", methods=["GET"])
def log():
    return jsonify({"entries": read_entries()})


if __name__ == "__main__":
    app.run(debug=True, port=5000)