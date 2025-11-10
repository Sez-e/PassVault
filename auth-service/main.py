from fastapi import FastAPI
from endpoints import router

app = FastAPI(title="Auth Service", version="1.0.0", root_path="/auth")

app.include_router(router)