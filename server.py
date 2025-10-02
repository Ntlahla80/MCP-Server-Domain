from typing import Dict, Any
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from datetime import datetime, timedelta
import google.generativeai as genai
import os
import requests
from dotenv import load_dotenv

# ----------------- Load .env -----------------
load_dotenv()

# ----------------- JWT Config -----------------
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "supersecretjwtkey")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_MINUTES = int(os.getenv("JWT_EXPIRATION_MINUTES", "60"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_jwt_token(username: str):
    expire = datetime.utcnow() + timedelta(minutes=JWT_EXPIRATION_MINUTES)
    payload = {"sub": username, "exp": expire}
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

def verify_jwt_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid JWT token")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid JWT token")

# ----------------- GitHub OAuth2 -----------------
GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
GITHUB_OAUTH_URL = "https://github.com/login/oauth/access_token"
GITHUB_API_USER = "https://api.github.com/user"

# ----------------- Gemini Setup -----------------
GEN_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEN_API_KEY:
    raise RuntimeError("No GEMINI_API_KEY found")

genai.configure(api_key=GEN_API_KEY)
MODEL = "models/gemini-2.5-flash"

print(f"[INFO] Using Gemini model: {MODEL}")

# ----------------- FastAPI App -----------------
app = FastAPI(title="MCP Server with GitHub + JWT Auth")

# ----------------- OAuth2 Login -----------------
@app.get("/github/login")
def github_login():
    """Step 1: Redirect user to GitHub login page"""
    url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={GITHUB_CLIENT_ID}&scope=read:user"
    )
    return {"login_url": url}

@app.get("/github/callback")
def github_callback(code: str):
    """Step 2: GitHub redirects back here with code. We exchange it for a token + JWT"""
    token_resp = requests.post(
        GITHUB_OAUTH_URL,
        headers={"Accept": "application/json"},
        data={
            "client_id": GITHUB_CLIENT_ID,
            "client_secret": GITHUB_CLIENT_SECRET,
            "code": code,
        },
    )
    token_json = token_resp.json()
    access_token = token_json.get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail="GitHub token exchange failed")

    # Get GitHub user info
    user_resp = requests.get(
        GITHUB_API_USER,
        headers={"Authorization": f"token {access_token}"}
    )
    username = user_resp.json().get("login")
    if not username:
        raise HTTPException(status_code=400, detail="Failed to get GitHub username")

    # Generate JWT token
    jwt_token = create_jwt_token(username)
    return {"jwt_token": jwt_token, "username": username}

# ----------------- Protected Endpoints -----------------
@app.get("/")
def root(user: str = Depends(verify_jwt_token)):
    return {"status": "ok", "message": f"Hello {user}, MCP Server is running"}

@app.get("/endpoints")
def list_endpoints(user: str = Depends(verify_jwt_token)):
    routes = [route.path for route in app.routes if hasattr(route, "path")]
    return {"available_endpoints": routes, "user": user}

@app.post("/generate_code")
def generate_code(payload: Dict[str, Any], user: str = Depends(verify_jwt_token)):
    spec = payload.get("spec", "")
    language = payload.get("language", "python")
    prompt = f"Generate {language} code for the following specification:\n{spec}"
    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content([prompt])
        code = response.text if hasattr(response, "text") else str(response)
    except Exception as e:
        code = f"Error: {e}"
    return {"user": user, "code": code, "notes": f"Generated using Gemini API model {MODEL}"}

@app.post("/review_code")
def review_code(payload: Dict[str, Any], user: str = Depends(verify_jwt_token)):
    code = payload.get("code", "")
    language = payload.get("language", "python")
    prompt = f"Review the following {language} code:\n\n{code}"
    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content([prompt])
        review = response.text if hasattr(response, "text") else str(response)
    except Exception as e:
        review = f"Error: {e}"
    return {"user": user, "summary": review, "issues": []}

@app.post("/explain_code")
def explain_code(payload: Dict[str, Any], user: str = Depends(verify_jwt_token)):
    code = payload.get("code", "")
    language = payload.get("language", "python")
    detail = payload.get("detail", "overview")
    prompt = f"Explain the following {language} code at {detail} level:\n\n{code}"
    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content([prompt])
        explanation = response.text if hasattr(response, "text") else str(response)
    except Exception as e:
        explanation = f"Error: {e}"
    return {"user": user, "explanation": explanation}

# ----------------- Run Server -----------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)

