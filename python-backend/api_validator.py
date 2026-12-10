import os
from functools import wraps
import jwt
from jwt import PyJWKClient
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

DOMAIN = os.getenv("AUTH0_DOMAIN", "").replace("https://", "").rstrip("/")
AUDIENCE = os.getenv("AUTH0_AUDIENCE")
ISSUER = f"https://{DOMAIN}/"
JWKS_URL = f"https://{DOMAIN}/.well-known/jwks.json"
jwks_client = PyJWKClient(JWKS_URL)


def require_auth(required_permission=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return jsonify({"error": "Missing or malformed Bearer token"}), 401

            token = auth_header.split(" ")[1]
            try:
                signing_key = jwks_client.get_signing_key_from_jwt(token)
                payload = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=["RS256"],
                    audience=AUDIENCE,
                    issuer=ISSUER,
                )
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token has expired"}), 401
            except jwt.InvalidAudienceError:
                return jsonify({"error": f"Invalid audience. Expected {AUDIENCE}"}), 401
            except jwt.InvalidIssuerError:
                return jsonify({"error": f"Invalid issuer. Expected {ISSUER}"}), 401
            except Exception as e:
                return jsonify({"error": f"Token validation failed: {str(e)}"}), 401

            # Check RBAC permission or OAuth scope if required by the route
            if required_permission:
                permissions = payload.get("permissions", [])
                scopes = payload.get("scope", "").split()
                if required_permission not in permissions and required_permission not in scopes:
                    return jsonify({
                        "error": "Insufficient permissions",
                        "required": required_permission,
                        "granted_permissions": permissions,
                        "granted_scopes": scopes,
                    }), 403

            g.token_payload = payload
            return f(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/api/protected")
@require_auth()
def protected():
    return jsonify({
        "message": "Valid token",
        "claims": g.token_payload,
    })


@app.route("/api/reports")
@require_auth(required_permission="read:reports")
def reports():
    return jsonify({
        "message": "Authorized to read reports",
        "user": g.token_payload.get("sub"),
        "permissions": g.token_payload.get("permissions", []),
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
