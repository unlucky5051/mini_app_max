from fastapi import APIRouter

from database.models import db
from database.seed import build_region_config

router = APIRouter(prefix="/api", tags=["region"])


@router.get("/region")
def get_region_config() -> dict:
    with db.connection_context():
        return build_region_config()
