from fastapi import APIRouter, Depends
from fastapi_utils.cbv import cbv
from .service import CortexService
from .dependencies import get_db_session
from .schema import CortexSettingsUpdate, QueryInput, QueryResponse
from app.core.auth import get_user
from uuid import UUID

cortex_router = APIRouter()


@cbv(cortex_router)
class CortexController:
    service: CortexService = Depends(get_db_session)

    @cortex_router.put("/update/settings")
    async def update_cortex_settings(self, settings_data: CortexSettingsUpdate, user= Depends(get_user)):
      return await self.service.update_cortex_settings(settings_data)
    
    @cortex_router.post("/chat/{author_handle}", response_model=QueryResponse)
    async def chat(self, query_input: QueryInput, author_handle: str,  user= Depends(get_user)):
        return await self.service.chat(query_input=query_input, author_handle=author_handle)

    @cortex_router.get("/chat/session/{session_id}")
    async def get_chat_session(self, session_id: UUID, user= Depends(get_user)):
        return self.service.get_session_history(session_id=session_id)

    @cortex_router.get("/chats/all/sessions/{author_handle}")
    async def get_all_user_sessions(self, author_handle: str, user= Depends(get_user)):
        return self.service.get_all_user_sessions_with_summary(author_handle=author_handle)
    