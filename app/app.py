
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h1>DevOps EKS Project CI/CD Automated</h1>
    <p>Application is running successfully!</p>
    <p>Deployed using Docker, Kubernetes and AWS EKS.</p>
    """

@app.route("/health")
def health():
    return jsonify(status="healthy"), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
