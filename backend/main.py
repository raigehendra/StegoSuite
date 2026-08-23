# from fastapi import FastAPI
# from routes import user

# app = FastAPI()


# app.include_router(user.router)


# @app.get("/")
# async def homepage():
#     return {"message": "hello world"}
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from routes import user ,evaluation

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user.router)
app.include_router(evaluation.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
