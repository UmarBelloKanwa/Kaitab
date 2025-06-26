from fastapi import APIRouter, Depends, Response, status, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .service import InterestService
from ..users.dependencies import get_auth

interest_router = APIRouter()

@cbv(interest_router)
class InterestController:
    service: InterestService = Depends(get_auth)
    
    @interest_router.get('/search-interest')
    def search_user_interests(self, query: str | None = None):
        return self.service.search_user_interests(query)
    
    @interest_router.post("/add-interest")
    def add_user_interests(self, interest_ids: list[int]):
        self.service.add_user_interests(interest_ids)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Interests added successfully"}
        )