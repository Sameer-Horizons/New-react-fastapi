from fastapi import FastAPI
from contextlib import asynccontextmanager
from . import models
from fastapi.middleware.cors import CORSMiddleware
from .Db import engine
from .routes.Routes import router
from fastapi.staticfiles import StaticFiles
from fastapi import WebSocket,WebSocketDisconnect,FastAPI
import asyncio
import os 


@asynccontextmanager
async def lifespan(app: FastAPI):
    
    print("Application starting Creating database tables.")
    
    models.Base.metadata.create_all(engine)
    
    try:
        yield
    finally:
        print("shutting down.")
        
        engine.dispose()
        print("Shutdown complete.")

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173","http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.mount("/static",StaticFiles(directory="static"),name="static")

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self,websocket:WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self,websocket:WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message:str, websocket:WebSocket):
        await websocket.send_text(message)

    async def broadcast(self,message:str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                self.disconnect(connection)
    
manager = ConnectionManager()

@app.websocket("/Ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket,client_id:int):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_personal_message(f"your 'Id':{client_id} You wrote : '{data}'",websocket)
            for web in websocket:
                if client_id in websocket==client_id:
                    pass
                else:
                    await manager.broadcast(f"C_id:{client_id} says : '{data}'")
                    break
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"C_id : {client_id}  status = 'Disconnected'")

# @app.post("/post")
# def add(request: userschema ,db: Session = Depends(get_db)):
#     adduser = models.Bank(**request.model_dump())
#     db.add(adduser)
#     db.commit()
#     db.refresh(adduser)
#     return {"message": "User created", "user": adduser}

# @app.post("/register-admin")
# def add_register(admin: schemas.AdminCreate, db: Session = Depends(get_db)):

#     existing = db.query(models.AddAdmin).filter(
#         (models.AddAdmin.email == admin.email) | (models.AddAdmin.AdminId == admin.AdminId)
#     ).first()
    
#     if existing:
#         return {"success": False, "message": "Admin already exists"}

#     new_admin = models.AddAdmin(
#         AdminId=admin.AdminId,
#         email=admin.email,
#         password=auth.hash_pass(admin.password),
#         role="admin"
#     )
#     db.add(new_admin)
#     db.commit()
#     return {"success": True, "message": "Admin created successfully"}

# @app.post("/register&adduser")
# def add_register(admin: schemas.Usercreate, db: Session = Depends(get_db)):
    
#     existing = db.query(models.AddUser).filter(
#         (models.AddUser.email == admin.email) | (models.AddUser.username == admin.username)
#     ).first()
    
#     if existing:
#         return {"success": False, "message": "Admin already exists"}
    
#     user_data = admin.model_dump()
#     user_data["password"] = auth.hash_pass(user_data["password"]) 

#     new_user = models.AddUser(**user_data)
#     db.add(new_user)
#     db.commit()
#     db.refresh(new_user)
#     return {"success": True, "message": "User created successfully"}

# # --- Login Logic (Admin) ---
# @app.post("/login")
# def login(data: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
#     user = db.query(models.AddAdmin).filter(models.AddAdmin.email == data.email).first()
    
#     if not user or not auth.verify_pass(data.password, user.password):
#         return {"success": False, "message": "Invalid credentials"}

#     token = auth.create_token(user.AdminId)
    
    
#     response.set_cookie(
#         key="token",
#         value=token,
#         httponly=True,
#         max_age=7 * 24 * 60 * 60,
#         samesite="lax",
#         secure=False  
#     )
#     return {"success": True}
# # --- Login Logic (User) ---
# @app.post("/loginuser")
# def login(data: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
#     user = db.query(models.AddUser).filter(models.AddUser.email == data.email).first()
    
#     if not user:
#         return {"success": False, "message": "user not found"}
#     try:
#         if not auth.verify_pass(data.password, user.password):
#             return {"success": False, "message": "Invalid credentials"}
#     except exceptions.UnknownHashError:
        
#         return {"success": False, "message": "Database error: invalid hash format"}

#     token = auth.create_token(user.username)
    
#     response.set_cookie(
#         key="token",
#         value=token,
#         httponly=True,
#         max_age=7 * 24 * 60 * 60,
#         samesite="lax",
#         secure=False  
#     )
#     return {"success": True}
# # --- Adding Store ---
# @app.post("/add-store")
# def add_store(store: schemas.StoreCreate, db: Session = Depends(get_db)):
    
#     existing = db.query(models.Addstore).filter( models.Addstore.email == store.email).first()
#     if existing:
#         return {"success": False, "message": "Email already exists"}

#     new_store = models.Addstore(**store.model_dump())

#     db.add(new_store)
#     db.commit()
#     db.refresh(new_store)
#     return {"success": True}
    

# @app.get("/get-store")
# def add_store(db: Session = Depends(get_db)):
#     getstore = db.query(models.Addstore).all()
#     return getstore

# @app.get("/get-users")
# def add_store(db: Session = Depends(get_db)):
#     getstore = db.query(models.AddUser).all()
#     return getstore

# @app.get("/get-rating")
# def add_store(db: Session = Depends(get_db)):
#     getrating = db.query(models.rating).all()
#     return getrating

# # --- Logout ---
# @app.post("/logout")
# def logout(response: Response):
#     response.delete_cookie("token")
#     return {"success": True, "message": "Logged out"}

# # --- Adding Admin with Cookie ---
# @app.post("/adding-admin")
# def adding_admin(data: schemas.AdminCreate, response: Response, db: Session = Depends(get_db)):
    
#     existing = db.query(models.AddAdmin).filter(models.AddAdmin.email == data.email).first()
#     if existing:
#         return {"success": False, "message": "Admin exist"}
#     new_admin = models.AddAdmin(
#         AdminId=data.AdminId,
#         role=data.role,
#         email=data.email,
#         password=auth.hash_pass(data.password)
#     )
#     db.add(new_admin)
#     db.commit()
#     db.refresh(new_admin)

    
#     token = auth.create_token(new_admin.AdminId)
#     response.set_cookie(
#         key="token",
#         value=token,
#         httponly=True,
#         max_age=604800, 
#         samesite="lax"
#     )
#     return {"success": True}

# # --- Rating Logic ---
# @app.post("/rating", status_code=status.HTTP_201_CREATED)
# def save_rating(data: schemas.RatingCreate, db: Session = Depends(get_db)):
#     existing_rating = db.query(models.rating).filter(models.rating.productId == data.productId,
#      models.rating.username == data.username).first()
    
#     if existing_rating:
#         existing_rating.rating = data.rating  
#         db.commit()
#         return {"message": "Rating updated"}
    
#     new_rating = models.rating(productId=data.productId,
#                                 username=data.username,
#                                rating=data.rating)
#     db.add(new_rating)
#     db.commit()
#     db.refresh(new_rating)
#     return {"message": "Rating saved"}