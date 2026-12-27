"""Single-process, local-only demo serving the built React app and API."""
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from backend import main

BUILD = Path(__file__).resolve().parents[1] / "Frontend&Dashboard" / "build"


@asynccontextmanager
async def lifespan(app):
    main.start_simulator()
    yield


app = FastAPI(title="JAN-PATH local simulation", lifespan=lifespan)
app.mount("/api", main.app)
app.mount("/", StaticFiles(directory=str(BUILD), html=True), name="dashboard")
