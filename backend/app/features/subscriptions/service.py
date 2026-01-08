from fastapi import HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select
from app.features.auth.schemas import CurrentUser, UserCookies
from app.core.config import STRIPE_WEBHOOK_SECRET, FRONTEND_URL, IS_PRODUCTION
from .models import Subscription, SubscriptionPlan, SubscriptionBenefit
from .constant import SubscriptionStatus, StripeStatus
from ..authors.models import AuthorProfile
from .schema import Plans, PlanAmount
from .stripe import stripe, stripe_client
from typing import Optional, List
from datetime import datetime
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
    
    def get_creator(self, creator_id: Optional[uuid.UUID] = None, handle: Optional[str] = None,):
        if not creator_id and not handle:
            # Default: current user
            creator_id = self.current_user.sub
        if creator_id and handle:
            raise ValueError("Provide either creator_id or handle, not both")
        if creator_id:
            field = getattr(
                AuthorProfile,
                f"{'user_' if creator_id == self.current_user.sub else ''}public_id"
            )
            condition = field == creator_id
        else:
            condition = AuthorProfile.handle == handle
        creator = self.session.exec(
            select(AuthorProfile)
            .where(condition)
            .options(
                selectinload(AuthorProfile.plans),
                selectinload(AuthorProfile.benefits)
            )
        ).first()
        return creator
    
    def stripe_return(self, creator_id: uuid.UUID):
        creator = self.get_creator(creator_id=creator_id)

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
        creator = self.get_creator(creator_id=creator_id)
        link = stripe.AccountLink.create(
            account=creator.stripe_account_id,
            type="account_onboarding",
            refresh_url=f"{REFRESH_URL}?creator_id={creator.public_id}",
            return_url=f"{RETURN_URL}?creator_id={creator.public_id}"
        )
        return RedirectResponse(link.url)
    

    def get_account_status(self, author_handle: Optional[str] = None):
        try:
            creator = self.get_creator(handle=author_handle) if author_handle else self.get_creator()

            if not creator or not creator.stripe_account_id:
                raise HTTPException(status_code=404, detail="Creator not found")
            
            account_id = creator.stripe_account_id
            account = stripe_client.v1.accounts.retrieve(account_id)

            configuration = (account.get("configuration") or {}).get("recipient") or {}
            capabilities = configuration.get("capabilities", {}).get("stripe_balance", {})

            payouts_enabled = capabilities.get("payouts", {}).get("status") == "active"
            charges_enabled = capabilities.get("stripe_transfers", {}).get("status") == "active"

            summary_status = ((account.get("requirements") or {}).get("summary") or {}) \
                .get("minimum_deadline", {}).get("status")

            details_submitted = (summary_status is None) or (summary_status == "eventually_due")

            account_active = payouts_enabled and charges_enabled and details_submitted

            free_plan_benefits: list[str] = [
                b.description
                for b in creator.benefits
                if not b.is_paid
            ]

            paid_plans = {
                "benefits": [
                    b.description
                    for b in creator.benefits
                    if b.is_paid
                ],
                "plans": [
                    plan.model_dump(exclude=["creator", "benefits"])
                    for plan in creator.plans
                ]
            }

            obj = {
                # "id": account["id"],
                # "payoutsEnabled": payouts_enabled,
                # "chargesEnabled": charges_enabled,
                # "detailsSubmitted": details_submitted,
                # "requirements": (account.get("requirements") or {}).get("entries"),
                # "isActive": account_active,  # connected to stripe
                # "premium": account_active and bool(creator.plans),
                "monetization_enabled": creator.monetization_enabled, 
                # "plans": {
                #     "free": {
                #         "benefits": free_plan_benefits,
                #     },
                #     "paid": paid_plans
                # }

                'id': 'acct_test123',
                'payoutsEnabled': True,
                'chargesEnabled': True,
                'detailsSubmitted': True,
                'requirements': [],
                'isActive': True, 
                "premium": True, # He before turn of subscription
                #"monetization_enabled": True, 
                "plans": {
                    "free": {
                        "benefits": free_plan_benefits,
                    },
                    "paid": paid_plans
                }

            }

            return obj

        except Exception as e:
            print(str(e))
            raise HTTPException(status_code=500, detail=str(e))

    def enable_payment(self, plans: Plans):
        creator = self.get_creator()
        if not creator or not creator.stripe_account_id:
            raise HTTPException(status_code=404, detail="Creator not found")
        
        if creator.stripe_status != StripeStatus.active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your Stripe account is not fully activated. Please reconnect your Stripe account to enable payments."
            )
        
        self.enable_monetization(creator=creator)

        created_plans: List[SubscriptionPlan] = []

        free_plan = plans.free

        for benefit in free_plan.benefits:
            plan_benefit = SubscriptionBenefit(
                description=benefit,
                is_paid=False,
            )
            self.session.add(plan_benefit)
        
        self.session.commit()

        paid_plan = plans.paid
        creator_id = creator.public_id
        
        benefits: List[str] = paid_plan.benefits
        plans: List[PlanAmount] = paid_plan.plans

        for plan in plans:
            existing = self.session.exec(
                select(SubscriptionPlan)
                .where(
                    SubscriptionPlan.creator_id == creator_id,
                    SubscriptionPlan.interval == plan.name,
                )
            ).first()

            if existing:
                continue

            # Create SubscriptionPlan
            plan = SubscriptionPlan(
                name=plan.name,     # Monthly / Annual
                price=float(plan.price),
                interval=plan.name.lower(),               # monthly / annual
                creator_id=creator_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

            self.session.add(plan)
            self.session.flush()  # ensures plan.id is available

            # Attach benefits
            for benefit in benefits:
                plan_benefit = SubscriptionBenefit(
                    plan_id=plan.id,
                    description=benefit,
                    is_paid=True,
                )
                self.session.add(plan_benefit)

            created_plans.append(plan)

        self.session.commit()

        return {"message": "You have successfully enabled payments", "status": "success"}

    def enable_monetization(self, creator: Optional[AuthorProfile] = None):
        if not creator: creator = self.get_creator()

        if creator.stripe_status != StripeStatus.active:
            raise ValueError("Stripe not connected")

        plans = self.session.exec(
            select(SubscriptionPlan)
            .where(SubscriptionPlan.creator_id == creator.public_id)
        ).all()

        if not plans:
            raise ValueError("At least one paid plan required")

        creator.monetization_enabled = True
        self.session.add(creator)
        self.session.commit()
    
    def disable_monetization(self):
        creator = self.get_creator()
        creator.monetization_enabled = False
        self.session.add(creator)
        self.session.commit()

    def _validate_creator_account(self, account_status: Optional[dict] = None):
        if not account_status:
            account_status: dict = self.get_account_status()

        required_fields = ["isActive", "premium", "monetization_enabled"]

        if not all(account_status.get(field) for field in required_fields):
            raise HTTPException(
                status_code=403,
                detail="Creator is not accepting subscriptions at this time"
            )
        
        return account_status


    def get_subscription_data(self, author_handle: str):
        creator = self.get_creator(handle=author_handle)
        if not creator:
            raise HTTPException(status_code=404, detail="Creator not found")
        
        if creator.stripe_status != StripeStatus.active.value:
            raise HTTPException(
                status_code=400,
                detail="Creator is not available for subscriptions"
            )
        
        if self.is_subscribed(creator.public_id):
            raise HTTPException(
                status_code=403,
                detail="You are already subscribed to this creator"
            )
        account_status: dict = self.get_account_status(author_handle=author_handle)
        self._validate_creator_account()
        return account_status
        
            
    def subscribe_author(self, author_handle: uuid.UUID):
        pass