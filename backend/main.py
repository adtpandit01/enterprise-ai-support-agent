from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError

from backend.auth import users_db, hash_password, verify_password, create_access_token
from backend.agent import agent


app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"

# ------------------------
# Auth Helpers
# ------------------------

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401)
        return email
    except JWTError:
        raise HTTPException(status_code=401)

# ------------------------
# Register
# ------------------------

@app.post("/register")
def register(email: str, password: str):
    if email in users_db:
        raise HTTPException(status_code=400, detail="User already exists")

    users_db[email] = hash_password(password)
    return {"message": "User registered"}

# ------------------------
# Login
# ------------------------

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    email = form_data.username
    password = form_data.password

    if email not in users_db:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    if not verify_password(password, users_db[email]):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    token = create_access_token({"sub": email})
    return {"access_token": token, "token_type": "bearer"}

# ------------------------
# Protected Chat Endpoint
# ------------------------

@app.post("/chat")
def chat(question: str, user: str = Depends(get_current_user)):
    result = agent.invoke({"question": question})
    return {"answer": result["answer"]}
