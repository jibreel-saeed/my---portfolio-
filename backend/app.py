
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import smtplib
from email.message import EmailMessage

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

    try:
        msg = EmailMessage()
        msg["Subject"] = f"Portfolio message from {name}"
        msg["From"] = os.environ["EMAIL_ADDRESS"]
        msg["To"] = os.environ["EMAIL_ADDRESS"]
        msg["Reply-To"] = email
        msg.set_content(
            f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}"
        )

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(
                os.environ["EMAIL_ADDRESS"],
                os.environ["EMAIL_APP_PASSWORD"]
            )
            server.send_message(msg)

        return jsonify({"message": "Message sent successfully!"}), 200

    except Exception:
        return jsonify({"error": "Unable to send message. Please try again."}), 500


if __name__ == "__main__":
    app.run()
