from fastapi import APIRouter, Depends, status, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .service import TopicService
from .dependencies import get_db_session
from .schemas import AddTopic

topic_router = APIRouter()


@cbv(topic_router)
class TopicController:
    service: TopicService = Depends(get_db_session)

    @topic_router.get("/search-topic")
    def search_user_topics(self, query: str | None = None):
        data = self.service.search_user_topics(query)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Topics fetched successfully", "data": data},
        )

    @topic_router.post("/add-topic")
    def add_user_topics(self, data: AddTopic):
        user, access_token = self.service.add_user_topics(data)
        response = JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "Topics added successfully, you have completed profile creation",
                "user": {
                    "public_id": str(user.public_id),
                    "contact": user.contact,
                    "contact_type": user.contact_type,
                    "is_verified": user.is_verified,
                    "is_profile_complete": user.is_profile_complete,
                },
            },
        )

        response.set_cookie(**access_token)
        
        

        return response

    @topic_router.get("/all-topics")
    def get_all_topics(self):
        topics = self.service.list_all_topics()
        topics_data = [
            {"id": topic.id, "name": topic.name, "category_id": topic.category_id}
            for topic in topics
        ]
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "All topics fetched successfully",
                "data": topics_data,
            },
        )