from sqlalchemy.orm import Session
from fastapi import Response
from pwdlib import exceptions
from Users import models, schemas
from ..auth import auth

class AuthController:
    def __init__(self, db: Session):
        self.db = db
        
    def login(self, data: schemas.LoginRequest, response: Response, model):
        user = self.db.query(model).filter(model.email == data.email).first()
        
        if not user or not auth.verify_pass(data.password, user.password):
            return {"success": False, "message": "Invalid credentials"}
        
        identity = getattr(user, "AdminId", user.email)
        token = auth.create_token(identity)
    
        response.set_cookie(
            key="token",
            value=token,
            httponly=True,
            max_age=604800,
            samesite="lax",
            secure=False  
        )
        return {"success": True}


    def create_admin(self, admin_data: schemas.AdminCreate):
        existing = self.db.query(models.AddAdmin).filter(
            (models.AddAdmin.email == admin_data.email) | 
            (models.AddAdmin.AdminId == admin_data.AdminId)
        ).first()
        if existing:
            return {"success": False, "message": "Admin already exists"}
        new_admin = models.AddAdmin(
            AdminId=admin_data.AdminId,
            email=admin_data.email,
            password=auth.hash_pass(admin_data.password),
            role=admin_data.role
        )
        self.db.add(new_admin)
        self.db.commit()
        return {"success": True, "message": "Admin created successfully"}
    
    def create_user(self,user_data: schemas.Usercreate):
        existing = self.db.query(models.AddUser).filter(
            (models.AddUser.email == user_data.email)|
            (models.AddUser.password == user_data.password)
            ).first()
        if existing:
            return{"success":False,"message":"User already exists"}
        new_user = models.AddUser(
        username=user_data.username,
        email=user_data.email,
        address=user_data.address,
        password=auth.hash_pass(user_data.password)
        )
        self.db.add(new_user)
        self.db.commit()
        return {"success":True,"message" : "USer created successfully"}
        
    # def login_process_admin(self, data: schemas.LoginRequest, response: Response):
    #     find_admin = self.db.query(models.AddAdmin).filter(models.AddAdmin.email==data.email).first()
        
    #     if not find_admin or not auth.verify_pass(data.password,find_admin.password):
    #         return {"success": False, "message": "Invalid credentials"}
    #     token = auth.create_token(find_admin.AdminId)
    
    #     response.set_cookie(
    #     key="token",
    #     value=token,
    #     httponly=True,
    #     max_age=7 * 24 * 60 * 60,
    #     samesite="lax",
    #     secure=False  
    #     )
    #     return{"success":True}
    
    # def login_process_user(self,data:schemas.LoginRequest,response:Response):
    #     find_user = self.db.query(models.AddUser).filter(models.AddUser.email == data.email).first()
    #     if not find_user or not auth.verify_pass(data.password,find_user.password):
    #         return {"success": False, "message": "Invalid credentials"}
        
    #     token = auth.create_token(find_user.email)
        
    #     response.set_cookie(
    #         key="token",
    #         value=token,
    #         httponly=True,
    #         max_age=7 * 24 * 60 * 60,
    #         samesite="lax",
    #         secure=False
    #     )
    #     return{"success":True}

    
    def add_store(self,store:schemas.StoreCreate):
        existing = self.db.query(models.Addstore).filter( models.Addstore.email == store.email).first()
        if existing:
            return {"success": False, "message": "Email already exists"}
        
        new_store = models.Addstore(**store.model_dump())
        self.db.add(new_store)
        self.db.commit()
        self.db.refresh(new_store)
        return {"success": True}
    

    def handle_rating(self, data: schemas.RatingCreate):
        existing = self.db.query(models.rating).filter(
            models.rating.productId == data.productId,
            models.rating.username == data.username
        ).first()
        
        if existing:
            existing.rating = data.rating
            self.db.commit()
            return {"message": "Rating updated"}
        
        new_rating = models.rating(**data.model_dump())
        self.db.add(new_rating)
        self.db.commit()
        return {"message": "Rating saved"}
