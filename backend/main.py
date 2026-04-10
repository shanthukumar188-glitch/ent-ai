from fastapi import FastAPI
from backend.routes import auth_routes, ask_routes
from backend.database import Base, engine
from backend.routes import chat_routes
app = FastAPI()


app.include_router(chat_routes.router)
app.include_router(auth_routes.router)
app.include_router(ask_routes.router)