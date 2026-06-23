from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import User
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ CORS (for frontend connection)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Create tables
Base.metadata.create_all(bind=engine)

# ✅ DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ✅ Home route
@app.get("/")
def home():
    return {"message": "Backend running ✅"}

# ✅ CREATE USER
@app.post("/users/")
def create_user(name: str, email: str, db: Session = Depends(get_db)):
    new_user = User(name=name, email=email)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created"}

# ✅ GET USERS
@app.get("/users/")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users
@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
        return {"message": "User deleted"}
    return {"message": "User not found"}
from models import AuthUser

# Signup
@app.post("/signup/")
def signup(username: str, password: str, db: Session = Depends(get_db)):
    user = AuthUser(username=username, password=password)
    db.add(user)
    db.commit()
    return {"message": "User created"}

# Login
@app.post("/login/")
def login(username: str, password: str, db: Session = Depends(get_db)):
    user = db.query(AuthUser).filter(
        AuthUser.username == username,
        AuthUser.password == password
    ).first()

    if user:
        return {"message": "Login success"}
    
    return {"message": "Invalid credentials"}
@app.put("/users/{user_id}")
def update_user(user_id: int, name: str, email: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if user:
        user.name = name
        user.email = email
        db.commit()
        return {"message": "User updated"}

    return {"message": "User not found"}