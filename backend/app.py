
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import requests

app = Flask(__name__)

CORS(app, resources={
    r"/api/*": {
        "origins": "https://jibreel-saeed.github.io"
    }
})


@app.route("/")
def home():
    return jsonify({"status": "Backend is running"})


@app.route("/api/contact", methods=["POST"])
def contact():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    message = data.get("message", "").strip()

    if not name or not email or not message:
        return jsonify({"error": "Please fill in all fields"}), 400

    if "\n" in email or "\r" in email:
        return jsonify({"error": "Invalid email address"}), 400

    api_key = os.environ.get("RESEND_API_KEY")
    recipient = os.environ.get("EMAIL_ADDRESS")

    if not api_key or not recipient:
        return jsonify({"error": "Email service is not configured."}), 500

    try:
        response = requests.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "from": "Portfolio Contact <onboarding@resend.dev>",
                "to": [recipient],
                "reply_to": email,
                "subject": f"Portfolio message from {name}",
                "text": (
                    f"Name: {name}\n"
                    f"Email: {email}\n\n"
                    f"Message:\n{message}"
                )
            },
            timeout=20
        )

        response.raise_for_status()

        return jsonify({
            "message": "Message sent successfully!"
        }), 200

    except requests.exceptions.RequestException:
        return jsonify({
            "error": "Unable to send message. Please try again."
        }), 500


if __name__ == "__main__":
    app.run()
