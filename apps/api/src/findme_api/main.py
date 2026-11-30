from fastapi import APIRouter, FastAPI

from findme_api import __version__
from findme_api.config import get_settings

v1 = APIRouter(prefix="/v1")


@v1.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__, "env": get_settings().app_env}


def create_app() -> FastAPI:
    app = FastAPI(title="find_me API", version=__version__)
    app.include_router(v1)
    return app


app = create_app()
