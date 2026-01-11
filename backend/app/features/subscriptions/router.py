from fastapi import APIRouter, Depends, Request
from fastapi_utils.cbv import cbv
from .service import SubscriptionService
from .dependencies import get_db_session
from app.core.auth import get_user
from uuid import UUID
from .schema import Plans, CheckoutSessionRequest

subscription_router = APIRouter()


@cbv(subscription_router)
class SubscriptionController:
    service: SubscriptionService = Depends(get_db_session)

    @subscription_router.post("/connect-account")
    def stripe_connect_account(self, user=Depends(get_user)):
      return self.service.stripe_connect_account()
    
    @subscription_router.get('/stripe-return')
    def stripe_return(self, creator_id: UUID):
      return self.service.stripe_return(creator_id)
    
    @subscription_router.post("/stripe/webhook")
    async def stripe_webhook(self, request: Request):
      payload = await request.body()
      sig_header = request.headers.get("stripe-signature")
      return self.service.stripe_webhook(sig_header=sig_header, payload=payload)
    
    @subscription_router.get("/reauth")
    def reauth(self, creator_id: UUID):
       return self.service.reauth(creator_id=creator_id)
    
    @subscription_router.get("/stripe/status")
    def get_stripe_account_status(self, user=Depends(get_user)):
       return self.service.get_account_status()
    
    @subscription_router.post("/enable-payment")
    def enable_payment(self, data: Plans, user=Depends(get_user)):
       return self.service.enable_payment(data)
    
    @subscription_router.post("/monetization/enable")
    def enable_monetization(self, user=Depends(get_user)):
      self.service.enable_monetization()
      return {"message": "You have successfully enabled monetization", "status": "success"}
    
    @subscription_router.post("/monetization/disable")
    def disable_monetization(self, user=Depends(get_user)):
      self.service.disable_monetization()
      return {"message": "You have successfully disabled monetization", "status": "success"}
    
    @subscription_router.get("/{author_handle}/data") # author handle
    def get_subscription_data(self, author_handle: str, user=Depends(get_user)):
       return self.service.get_subscription_data(author_handle)
    
    @subscription_router.post("/create-checkout-session")
    def create_checkout_session(self, data: CheckoutSessionRequest, user=Depends(get_user)):
       return self.service.create_checkout_session(data=data)
    
    @subscription_router.post("/{author_handle}/free")
    def subscribe_author(self, author_handle: str, user=Depends(get_user)):
       return self.service.subscribe_free_plan(author_handle)
       

    