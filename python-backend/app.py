import os
import json
from urllib.parse import quote_plus, urlencode
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from flask import Flask, redirect, session, url_for

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("APP_SECRET_KEY", "local-exam-secret-key")

DOMAIN = os.getenv("DOMAIN", "").replace("https://", "").rstrip("/")
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
AUDIENCE = os.getenv("AUDIENCE")

oauth = OAuth(app)
oauth.register(
    "auth0",
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    client_kwargs={
        "scope": "openid profile email",
    },
    server_metadata_url=f"https://{DOMAIN}/.well-known/openid-configuration",
)

@app.route("/")
def home():
    user = session.get("user")
    if not user:
        return '<h3>Not logged in</h3><a href="/login">Login with Auth0</a>'
    return (
        f'<h3>Logged in as {user["userinfo"].get("email")}</h3>'
        f'<a href="/logout">Logout</a>'
        f'<pre>{json.dumps(user, indent=2)}</pre>'
    )

@app.route("/login")
def login():
    authorize_kwargs = {"redirect_uri": url_for("callback", _external=True)}
    if AUDIENCE:
        authorize_kwargs["audience"] = AUDIENCE
    return oauth.auth0.authorize_redirect(**authorize_kwargs)

@app.route("/callback")
def callback():
    token = oauth.auth0.authorize_access_token()
    session["user"] = token
    return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(
        f"https://{DOMAIN}/v2/logout?"
        + urlencode(
            {
                "returnTo": url_for("home", _external=True),
                "client_id": CLIENT_ID,
            },
            quote_via=quote_plus,
        )
    )

if __name__ == "__main__":
    app.run(port=5001, debug=True)
