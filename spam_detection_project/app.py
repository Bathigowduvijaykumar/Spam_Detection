
from pathlib import Path
import csv

from flask import Flask, render_template, request, jsonify
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "messages.csv"


# Load dataset
def load_dataset():

    messages = []
    labels = []

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    with open(DATA_FILE, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV file is empty.")

        # Normalize column names
        reader.fieldnames = [
            name.strip().lower()
            for name in reader.fieldnames
        ]

        if "message" not in reader.fieldnames or "label" not in reader.fieldnames:
            raise ValueError(
                "CSV must contain label,message columns. "
                f"Found: {reader.fieldnames}"
            )

        for row in reader:

            message = (row.get("message") or "").strip()
            label = (row.get("label") or "").strip().lower()

            if message and label in ["spam", "ham"]:
                messages.append(message)
                labels.append(label)

    if len(messages) < 2 or len(set(labels)) < 2:
        raise ValueError(
            "Dataset must contain both spam and ham messages."
        )

    return messages, labels


# Load training data
messages, labels = load_dataset()


# Machine learning model
model = Pipeline([

    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        lowercase=True,
        strip_accents="unicode"
    )),

    ("classifier", MultinomialNB(alpha=0.35))

])


# Train model
model.fit(messages, labels)

print("Spam detection model trained successfully!")
print("Total messages:", len(messages))


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()

    if not message:

        return jsonify({
            "error": "Please enter a message."
        }), 400

    if len(message) > 5000:

        return jsonify({
            "error": "Message is too long."
        }), 400

    probabilities = model.predict_proba([message])[0]

    classes = model.named_steps["classifier"].classes_

    scores = dict(zip(classes, probabilities))

    prediction = max(scores, key=scores.get)

    confidence = round(
        scores[prediction] * 100, 2
    )

    return jsonify({

        "prediction": prediction,

        "confidence": confidence,

        "spam_probability": round(
            scores.get("spam", 0) * 100, 2
        ),

        "ham_probability": round(
            scores.get("ham", 0) * 100, 2
        )

    })


if __name__ == "__main__":

    app.run(debug=True)
