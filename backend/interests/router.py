from fastapi import APIRouter, Depends, status, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .service import InterestService
from .dependencies import get_auth
from .schemas import AddInterest

interest_router = APIRouter()

@cbv(interest_router)
class InterestController:
    service: InterestService = Depends(get_auth)
    
    @interest_router.get('/search-interest')
    def search_user_interests(self, query: str | None = None):
        data = self.service.search_user_interests(query)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "Interests fetched successfully",
                "data": data
            }
        )
    
    @interest_router.post("/add-interest")
    def add_user_interests(self, data: AddInterest):
        try:
            user, access_token = self.service.add_user_interests(data)
            response = JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "message": "Interests added successfully, you have completed profile creation",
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
