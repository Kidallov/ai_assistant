from fastapi import FastAPI
from app.api.ask import router as ask_router

app = FastAPI(title="SaaS Support Assistant API")
app.include_router(ask_router)
