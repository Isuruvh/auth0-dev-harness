import os
import requests
import jwt
from dotenv import load_dotenv

load_dotenv()

DOMAIN = os.getenv("AUTH0_DOMAIN")
CLIENT_ID = os.getenv("AUTH0_CLIENT_ID")
CLIENT_SECRET = os.getenv("AUTH0_CLIENT_SECRET")
AUDIENCE = f"https://{DOMAIN}/api/v2/"

def get_mgmt_token():
    url = f"https://{DOMAIN}/oauth/token"
    payload = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "audience": AUDIENCE,
        "grant_type": "client_credentials"
    }
    resp = requests.post(url, json=payload)
    resp.raise_for_status()
    return resp.json()["access_token"]

def simulate_management_api():
    token = get_mgmt_token()
    decoded = jwt.decode(token, options={"verify_signature": False})
    print("Granted Scopes:", decoded.get("scope"))

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # 1. List users (GET /api/v2/users)
    users_resp = requests.get(f"https://{DOMAIN}/api/v2/users", headers=headers)
    users_resp.raise_for_status()
    users = users_resp.json()

    if not users:
        print("No users found in tenant. Create a test user first.")
        return

    target_user = users[0]
    user_id = target_user["user_id"]
    print(f"Found user: {target_user.get('email')} ({user_id})")

    # 2. Update user_metadata (PATCH /api/v2/users/{id})
    patch_data = {
        "user_metadata": {
            "exam_drill": "passed",
            "preferred_stack": "python_vanilla_js"
        }
    }
    patch_resp = requests.patch(
        f"https://{DOMAIN}/api/v2/users/{user_id}",
        headers=headers,
        json=patch_data
    )
    patch_resp.raise_for_status()
    print("Updated Metadata:", patch_resp.json().get("user_metadata"))

if __name__ == "__main__":
    simulate_management_api()
