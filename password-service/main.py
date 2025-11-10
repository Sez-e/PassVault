from fastapi import FastAPI
from endpoints import router

app = FastAPI(title="Password Service", version="1.0.0", root_path="/password")

app.include_router(router)

