from fastapi import FastAPI
import jwt
from fastapi import File, UploadFile, Header ,HTTPException, status, Depends
import os
from fastapi.staticfiles import StaticFiles

from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"



app = FastAPI()

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def require_token(authorization: str = Header(None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.split(" ",1)[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"username": payload.get("sub") or ""}
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    

@app.get("/")
async def read_root():
    return {"message": "Hello World"}

@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"name": name}

@app.get("/search")
async def search(name: str, age: int):
    return {"name": name, "age": age}

customers = []
@app.post("/customer")
async def create_customer(customer: dict):
    customers.append(customer)
    return {"message": "Customer created", "customer": customers}

@app.put("/customer/{id}")
async def update_customer(id: int, customer: dict):
    customers[id] = customer
    return {"message": "Customer updated", "customer": customers}

@app.delete("/customer/{id}")
async def delete_customer(id: int):
    customers.pop(id)
    return {"message": "Customer deleted", "id": id}

@app.post("/upload")
async def upload_file(myfile: UploadFile = File(...)):
    dir = "./uploads"
    if not os.path.exists(dir):
        os.makedirs(dir)
    file_path = os.path.join(dir, myfile.filename)
    with open(file_path, "wb") as file:
        file.write(myfile.file.read())
    return {"filename": myfile.filename}


@app.get('/env_value')
async def env_value():
    return {"env_value": os.getenv("SECRET_KEY")}

@app.post('/login')
async def login(data: dict):
    if data.get("username") == "admin" and data.get("password") == "admin":
        token = jwt.encode({'sub': data['username']}, SECRET_KEY, ALGORITHM)
        return {"token": token}
    else:
        raise HTTPException(status_code=401, detail="Invalid username or password")

@app.get('/me')
async def me(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = authorization.split(" ",1)[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"username": payload.get("sub") or ""}
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get('/protected')
async def protected(user: str = Depends(require_token)):
    return {"message": f"Protected route {user}"}
