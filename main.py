from fastapi import FastAPI
from routes.llm import router as llm_router

app = FastAPI()

app.include_router(
    llm_router,
    prefix="/api/v1/llm",
    tags=["LLM"]
)


@app.get("/")
def home():
    return {"message": "API is running"}