from fastapi import APIRouter

from app.api.v1 import (
    analytics,
    auth,
    creator_bot,
    creators,
    export_api,
    integrations_wb,
    products,
    users_admin,
    videos,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(creators.router)
api_router.include_router(videos.router)
api_router.include_router(products.router)
api_router.include_router(analytics.router)
api_router.include_router(integrations_wb.router)
api_router.include_router(export_api.router)
api_router.include_router(users_admin.router)
api_router.include_router(creator_bot.router)
