from fastapi import FastAPI
from routes.llm import router as llm_router
from routes.activities import router as activities_router

app = FastAPI()

app.include_router(
    llm_router,
    prefix="/api/v1/llm",
    tags=["LLM"]
)

app.include_router(
    activities_router,
    prefix="/api/v1/activities",
    tags=["Activities"]
)

@app.get("/")
def home():
    return {"message": "API is running"}