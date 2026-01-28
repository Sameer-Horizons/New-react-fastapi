from fastapi import FastAPI, Depends, Response, status,APIRouter,exceptions
from sqlalchemy.orm import Session
from Users import models, schemas
from ..auth import auth
from ..Db import get_db
from ..schemas import userschema
from Users.routes import controllers
from .controllers import AuthController

router = APIRouter( tags=["Auth"])
app = FastAPI()


# @router.post("/post")
# def add(request: userschema ,db: Session = Depends(get_db)):
#     adduser = models.Bank(**request.model_dump())
#     db.add(adduser)
#     db.commit()
#     db.refresh(adduser)
#     return {"message": "User created", "user": adduser}

@router.post("/register-admin")
def admin_register(admin: schemas.AdminCreate, db: Session = Depends(get_db)):
    return AuthController(db).create_admin(admin)

@router.post("/register&adduser")
def user_register(user: schemas.Usercreate, db: Session = Depends(get_db)):
    return AuthController(db).create_user(user)
    
#Login Logic (Admin)
@router.post("/login")
def login(data: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    return AuthController(db).login(data,response,models.AddAdmin)

#login logic (User)
@router.post("/loginuser")
def login(data: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    return AuthController(db).login(data,response,models.AddUser)
    
    
#adding store
@router.post("/add-store")
def add_store(store: schemas.StoreCreate, db: Session = Depends(get_db)):
    return AuthController(db).add_store(store)
    

@router.get("/get-store")
def add_store(db: Session = Depends(get_db)):
    getstore = db.query(models.Addstore).all()
    return getstore

@router.get("/get-users")
def add_store(db: Session = Depends(get_db)):
    getstore = db.query(models.AddUser).all()
    return getstore

@router.get("/get-rating")
def add_store(db: Session = Depends(get_db)):
    getrating = db.query(models.rating).all()
    return getrating

#logout
@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("token")
    return {"success": True, "message": "Logged out"}

#adding admin with cookie
@router.post("/adding-admin")
def adding_admin(data: schemas.AdminCreate, db: Session = Depends(get_db)):
    return AuthController(db).create_admin(data)

#rating logic 
@router.post("/rating", status_code = status.HTTP_201_CREATED)
def save_rating(data: schemas.RatingCreate, db: Session = Depends(get_db)):
    return AuthController(db).handle_rating(data)