from fastapi import HTTPException, status
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select
from app.features.auth.schemas import CurrentUser, UserCookies
from app.core.config import STRIPE_WEBHOOK_SECRET, FRONTEND_URL, IS_PRODUCTION
from .models import Subscription
from .constant import SubscriptionStatus, StripeStatus
from ..authors.models import AuthorProfile
from .stripe import stripe
from typing import Optional
import uuid

REFRESH_URL = f"{FRONTEND_URL}/stripe/reauth"
RETURN_URL = f"{FRONTEND_URL}/stripe/return"

ROOT_DOMAIN = "feedple.com" if IS_PRODUCTION else "lvh.me:3000"

FRONTEND_PAYMENT_PAGE = "/settings/payments"


class SubscriptionService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser | None,
        cookies: UserCookies,
    ):
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
    
    def is_subscribed(self, author_public_id: uuid.UUID) -> bool:
        statement = (
            select(Subscription)
            .where(
                Subscription.creator_id == author_public_id,
                Subscription.user_id == self.current_user.sub,
                Subscription.status == SubscriptionStatus.active,
            )
        )
        result = self.session.exec(statement).first()
        return result is not None
    
    def stripe_connect_account(self) -> dict:
        try:
            creator = self.get_creator()
            if not creator:
                raise HTTPException(status_code=404, detail="Creator not found")
        
            email = creator.contact
            
            stripe_account = stripe.Account.create(
                type="express",
                #country=data.country,
                email=email,
                capabilities={"transfers": {"requested": True}}
            )

            creator.stripe_account_id = stripe_account.id
            creator.stripe_status = StripeStatus.pending

            self.session.add(creator)
            self.session.commit()
            
            account_link = stripe.AccountLink.create(
                account=stripe_account.id,
                type="account_onboarding",
                refresh_url=f"{REFRESH_URL}?creator_id={creator.public_id}",
                return_url=f"{RETURN_URL}?creator_id={creator.public_id}"
            )

            return {"url": account_link.url}
        
        except Exception as e:
            print("Stripe error:", str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    def get_creator(self, creator_id: Optional[uuid.UUID] = None):
        field = getattr(AuthorProfile, f"{'user_' if not creator_id else ''}public_id")
        creator_id = creator_id or self.current_user.sub
        creator = self.session.exec(
            select(AuthorProfile)
            .where(field == creator_id)
        ).first()
        return creator
    
    def stripe_return(self, creator_id: uuid.UUID):
        creator = self.get_creator(creator_id)

        if not creator or not creator.stripe_account_id:
            raise HTTPException(status_code=404, detail="Creator not found")

        account = stripe.Account.retrieve(creator.stripe_account_id)

        if not account.details_submitted:
            creator.stripe_status = StripeStatus.pending

        elif not account.charges_enabled or not account.payouts_enabled:
            creator.stripe_status = StripeStatus.restricted

        else:
            creator.stripe_status = StripeStatus.active

        self.session.add(creator)
        self.session.commit()

        # UI can decide what to show based on status
        # return {
        #     "stripe_status": creator.stripe_status,
        #     "message": "Stripe onboarding status updated"
        # }

        URL = f"https://{creator.handle}.{ROOT_DOMAIN}"

        return RedirectResponse(
            url=f"{URL}/{FRONTEND_PAYMENT_PAGE}?stripe=success", # this should be subdomain
            status_code=302
        )

    def stripe_webhook(self, payload, sig_header):
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, STRIPE_WEBHOOK_SECRET
            )
        except stripe.error.SignatureVerificationError:
            raise HTTPException(status_code=400, detail="Invalid signature")

        # Only handle relevant events
        if event.type in ["account.updated", "capability.updated"]:
            account = event.data.object
            self.update_creator_stripe_status(account)

        return {"status": "success"}
    
    def update_creator_stripe_status(self, account):
        creator = self.session.exec(
            select(AuthorProfile)
            .where(AuthorProfile.stripe_account_id == account.id)
        ).first()

        if not creator:
            return

        if not account.details_submitted:
            creator.stripe_status = StripeStatus.pending
        elif not account.charges_enabled or not account.payouts_enabled:
            creator.stripe_status = StripeStatus.restricted
        else:
            creator.stripe_status = StripeStatus.active

        self.session.add(creator)
        self.session.commit()

    def reauth(self, creator_id: uuid.UUID):
        creator = self.get_creator(creator_id)
        link = stripe.AccountLink.create(
            account=creator.stripe_account_id,
            type="account_onboarding",
            refresh_url=f"{REFRESH_URL}?creator_id={creator.public_id}",
            return_url=f"{RETURN_URL}?creator_id={creator.public_id}"
        )
        return RedirectResponse(link.url)

