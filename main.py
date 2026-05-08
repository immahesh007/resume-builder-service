from fastapi import FastAPI

from routes.generate import router as generate_router

app = FastAPI(
    title="Resume Factory Service",
    version="1.0.0",
    description="Compiles PDF resumes from structured JSON data via LaTeX/XeTeX.",
)

app.include_router(generate_router)
