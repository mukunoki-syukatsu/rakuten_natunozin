from fastapi import FastAPI
from typing import Dict
from api import wishlist, shelter, item, users
from fastapi.middleware.cors import CORSMiddleware

# Main APP
app = FastAPI()

# Allows Streamlit
origins = [    
    "http://localhost",
    "http://localhost:8501",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"], 
)

# Wishlist API Router
app.include_router(wishlist.router, prefix="/wishlist", tags=["Wishlist"])
app.include_router(shelter.router, prefix="/shelter",tags=["shelter"])
app.include_router(item.router, prefix="/item",tags=["item"])
# User(testing)
app.include_router(users.router, prefix="/users",tags=["users"])

# Default
@app.get("/")
def read_root() -> Dict[str, str]:
    """
    You just reach the root path of our API (team8).
    """
    return {"message": "Hello, World! Welcome to our Disaster 4B API."}
