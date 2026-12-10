// === SWAP EXAM CREDENTIALS HERE ===
const CONFIG = {
  domain: "https://dev-awdugpzmiwhv0oqx.au.auth0.com",
  clientId: "ZdEZqVOAbMN8rZzA5capxrdgdrq1fbAn",
  audience: "https://exam-api",  // Optional: leave blank if testing OIDC only
  scope: "openid profile email read:reports"
};

let auth0Client = null;
const out = document.getElementById("output");

function parseJwt(token) {
  const base64Url = token.split(".")[1];
  const base64 = base64Url.replace(/-/g, "+").replace(/_/g, "/");
  return JSON.parse(atob(base64));
}

document.getElementById("btn-login").onclick = async () => {
  if (!auth0Client) {
    out.textContent = "Cannot login: auth0Client is not initialized yet. Check error above.";
    return;
  }
  await auth0Client.loginWithRedirect();
};

document.getElementById("btn-logout").onclick = () => {
  if (!auth0Client) return;
  auth0Client.logout({ logoutParams: { returnTo: window.location.origin } });
};

document.getElementById("btn-token").onclick = async () => {
  if (!auth0Client) return;
  try {
    const token = await auth0Client.getTokenSilently();
    out.textContent = "Raw Access Token:\n" + token + "\n\nDecoded Payload:\n" + JSON.stringify(parseJwt(token), null, 2);
  } catch (err) {
    out.textContent = "Token Error: " + err.message;
  }
};

document.getElementById("btn-api").onclick = async () => {
  if (!auth0Client) return;
  try {
    const token = await auth0Client.getTokenSilently();
    const res = await fetch("http://127.0.0.1" + ":5000/api/protected", {
      headers: { Authorization: `Bearer ${token}` }
    });
    const data = await res.json();
    out.textContent = `API Response (${res.status}):\n` + JSON.stringify(data, null, 2);
  } catch (err) {
    out.textContent = "API Error: " + err.message;
  }
};


async function init() {
  out.textContent = "Initializing Auth0 SDK...";
  try {
    if (!window.auth0) {
      throw new Error("window.auth0 is undefined. Check script tag order.");
    }

    auth0Client = await window.auth0.createAuth0Client({
      domain: CONFIG.domain,
      clientId: CONFIG.clientId,
      authorizationParams: {
        redirect_uri: window.location.origin,
        ...(CONFIG.audience && { audience: CONFIG.audience }),
        scope: CONFIG.scope
      }
    });

    if (window.location.search.includes("code=") && window.location.search.includes("state=")) {
      await auth0Client.handleRedirectCallback();
      window.history.replaceState({}, document.title, "/");
    }

    const isAuthenticated = await auth0Client.isAuthenticated();
    if (isAuthenticated) {
      const idTokenClaims = await auth0Client.getIdTokenClaims();
      out.textContent = "ID Token Claims:\n" + JSON.stringify(idTokenClaims, null, 2);
    } else {
      out.textContent = "SDK Ready on " + window.location.origin + ". Click Login.";
    }
  } catch (err) {
    out.textContent = "Init Error: " + err.message;
  }
}

init();