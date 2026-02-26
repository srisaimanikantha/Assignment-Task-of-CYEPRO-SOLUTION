from fastapi import FastAPI
from src.api.routes import router

app = FastAPI(title="Notification Prioritization Engine", version="1.0.0")

app.include_router(router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
