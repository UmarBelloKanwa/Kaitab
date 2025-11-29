from fastapi import APIRouter, Depends
from fastapi_utils.cbv import cbv
from .service import CortexService
from .dependencies import get_db_session
from .schema import CortexSettingsUpdate
from app.core.auth import get_user

cortex_router = APIRouter()


@cbv(cortex_router)
class CortexController:
    service: CortexService = Depends(get_db_session)

    @cortex_router.put("/update/settings")
    async def update_cortex_settings(self, settings_data: CortexSettingsUpdate, user= Depends(get_user)):
      return await self.service.update_cortex_settings(settings_data)