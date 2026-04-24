from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ab_testing_platform.backend.experiment_routes import router as experiment_router


app = FastAPI(title="A/B Testing & Experimentation Analytics Platform", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(experiment_router)


@app.get("/")
def root():
    return {
        "message": "A/B Testing Platform API is running",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
