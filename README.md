Auth0 Developer Harness (Vanilla JS + Python)

A lightweight, zero-bundler local development harness built with Vanilla JavaScript and Python (Flask) to rapidly configure, test, and verify Auth0 authentication, authorization, RBAC, Management API operations, and Post-Login Actions.

Project Structure

Show Code
Download diagram SVG

Port & Application Mapping


Component	Local Address	Auth0 Dashboard Type	Purpose
spa-vanilla
	http://localhost:3000	Single Page Application	Browser OIDC login (PKCE), ID & Access Token inspection
api_validator.py
	http://127.0.0.1:5000	Custom API (Applications > APIs)	Validates RS256 JWTs via JWKS, aud, and permissions
app.py
	http://localhost:5001	Regular Web Application	Server-side Authorization Code flow using Client Secret
m2m_helper.py
	CLI Script	Machine-to-Machine App	Client Credentials token exchange & Management API calls


Quick Setup & Startup


1. Python Backend Environment

Create and activate a virtual environment inside python-backend/, then install dependencies:
powershell
cd python-backend
python -m venv .venv
.venv\Scripts\activate
pip install flask flask-cors authlib pyjwt[crypto] requests python-dotenv
Use code with caution.
Create python-backend/.env using bare hostnames (no https:// on AUTH0_DOMAIN):
env
AUTH0_DOMAIN=your-tenant.au.auth0.com
AUTH0_AUDIENCE=https://dev-api
APP_SECRET_KEY=local-flask-session-key-123

# Regular Web Application (used by app.py)
WEB_CLIENT_ID=your_regular_web_app_client_id
WEB_CLIENT_SECRET=your_regular_web_app_client_secret

# Machine-to-Machine Application (used by m2m_helper.py)
M2M_CLIENT_ID=your_m2m_app_client_id
M2M_CLIENT_SECRET=your_m2m_app_client_secret
Use code with caution.
Start the protected API validator (Terminal 1):
powershell
python api_validator.py
Use code with caution.
(Optional) Start the Regular Web App (Terminal 2):
powershell
python app.py
Use code with caution.

2. Vanilla JS SPA Frontend

1. Open spa-vanilla/app.js and update the CONFIG block with your SPA Domain (bare hostname without https://), Client ID, and Audience (https://dev-api).
2. Start the static server on port 3000 (Terminal 3):
powershell
cd spa-vanilla
python -m http.server 3000
Use code with caution.
3. Open http://localhost:3000 in your browser.
	• Important: Always use localhost (not 127.0.0.1 or [::]) for the SPA so the browser enables window.crypto.subtle for PKCE.

Auth0 Tenant Configuration Checklist


Single Page Application (spa-vanilla)

• Allowed Callback URLs: http://localhost:3000
• Allowed Logout URLs: http://localhost:3000
• Allowed Web Origins: http://localhost:3000
• API Access: Enable User-delegated Access for your Custom API.

Regular Web Application (app.py)

• Allowed Callback URLs: http://localhost:5001/callback
• Allowed Logout URLs: http://localhost:5001
• API Access: Enable User-delegated Access for your Custom API.

Custom API (api_validator.py)

• Identifier: https://dev-api
• Signing Algorithm: RS256
• RBAC Settings: Enable Enable RBAC and Add Permissions in the Access Token.
• Permissions: Add custom permissions (e.g., read:reports) and assign them to your test user or role.

Machine-to-Machine App (m2m_helper.py)

• Grant Types: Ensure Client Credentials is enabled.
• APIs Tab: Authorize Auth0 Management API with required scopes (read:users, update:users, create:users, read:roles, etc.).

Post-Login Action Reference Pattern

When adding custom claims or calling external APIs inside an Auth0 Post-Login Action:
1. Namespace Custom Claims: Always prefix custom claims with an https:// URI that is not your *.auth0.com tenant domain; otherwise Auth0 silently drops them.
2. Use Action Secrets: Store API keys in the Action's Secrets drawer and read them via event.secrets.<KEY_NAME> instead of hardcoding credentials.
3. Deploy AND Apply: Click Deploy inside the Action editor, then drag the Action onto Actions > Triggers > post-login and click Apply.
javascript
exports.onExecutePostLogin = async (event, api) => {
  const namespace = 'https://example.com';

  if (event.authorization) {
    api.idToken.setCustomClaim(`${namespace}/roles`, event.authorization.roles);
    api.accessToken.setCustomClaim(`${namespace}/roles`, event.authorization.roles);
  }

  const preferredStack = event.user.user_metadata?.preferred_stack || 'none';
  api.idToken.setCustomClaim(`${namespace}/preferred_stack`, preferredStack);
  api.accessToken.setCustomClaim(`${namespace}/preferred_stack`, preferredStack);
};
Use code with caution.

Troubleshooting Quick Reference

• 401 Invalid Audience: Ensure CONFIG.audience in app.js matches AUTH0_AUDIENCE in .env and your API Identifier in Auth0, then log out and log back in to clear cached tokens.
• 403 Forbidden on /oauth/token: Confirm the M2M app has Client Credentials enabled under Advanced Settings > Grant Types and is authorized under Client Access for the target API.
• SPA Buttons Unresponsive: Verify the browser URL is http://localhost:3000 (secure origin required for Web Crypto API) and the Auth0 SPA SDK <script> loads before app.js.
• Git Hygiene: Always exclude .venv/ and .env in .gitignore before pushing to GitHub.