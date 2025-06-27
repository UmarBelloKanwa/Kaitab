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
        try:
            user, access_token = self.service.add_user_interests(interest_ids)
            response = JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "Interests added successfully",
                    "user": {
                        "public_id": str(user.public_id),
                        "contact": user.contact,
                        "contact_type": user.contact_type,
                        "is_verified": user.is_verified,
                        "is_profile_complete": user.is_profile_complete
                    }
                }
            )
            
            response.set_cookie(**access_token)
            
            return response

        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
