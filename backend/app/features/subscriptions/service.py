from unittest import result
from click import UUID
from fastapi import HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select
from app.features.auth.schemas import CurrentUser, UserCookies
from app.core.config import STRIPE_WEBHOOK_SECRET, FRONTEND_URL, IS_PRODUCTION
from .models import Subscription, SubscriptionPlan, SubscriptionBenefit, CreatorPrice, CreatorProduct
from .constant import SubscriptionPlanType, SubscriptionStatus, SubscriptionTier, StripeStatus
from ..authors.models import AuthorProfile
from .schema import Plans, PlanAmount, CheckoutSessionRequest
from .stripe import stripe, stripe_client
from ..users.models import User
from typing import Optional, List
from datetime import datetime
from dateutil.relativedelta import relativedelta  # better for months/years
import uuid

REFRESH_URL = f"{FRONTEND_URL}/stripe/reauth"
RETURN_URL = f"{FRONTEND_URL}/stripe/return"

ROOT_DOMAIN = "feedple.com" if IS_PRODUCTION else "lvh.me:3000"

FRONTEND_PAYMENT_PAGE = "/settings/payments"

APPLICATION_FEE_TAX = 20 # 20%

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
    
    def get_subscription_plan(self, author_public_id: uuid.UUID) -> Subscription:
        statement = (
            select(Subscription)
            .where(
                Subscription.creator_id == author_public_id,
                Subscription.user_id == self.current_user.sub,
                Subscription.status == SubscriptionStatus.active,
            )
        )
        result = self.session.exec(statement).first()
        return result
    
    def is_subscribed(self, author_public_id: uuid.UUID) -> bool:
        result = self.get_subscription_plan(author_public_id=author_public_id)
        return result is not None
    
    def get_subscription_plan_type(self, author_public_id: uuid.UUID) -> SubscriptionPlanType | None:
        sub: Subscription = self.get_subscription_plan(author_public_id=author_public_id)
        return sub.plan_type if sub else None
    
    def stripe_connect_account(self) -> dict:
        try:
            creator = self.get_creator()
            if not creator:
                raise HTTPException(status_code=404, detail="Creator not found")
        
            email = creator.contact
            
            stripe_account = stripe.Account.create(
                type="express",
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
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid payload")
        except stripe.error.SignatureVerificationError:
            raise HTTPException(status_code=400, detail="Invalid signature")

        event_type = event["type"]
        data = event["data"]["object"]

        # -------------------------------------------------
        # Creator account updates (Stripe Connect)
        # -------------------------------------------------
        if event_type in ("account.updated", "capability.updated"):
            self.update_creator_stripe_status(data)
            return {"status": "success"}

        # -------------------------------------------------
        # Checkout completed → attach subscription ID
        # -------------------------------------------------
        if event_type == "checkout.session.completed":
            stripe_sub_id = data.get("subscription")
            stripe_customer_id = data.get("customer")

            if not stripe_sub_id:
                return {"status": "ignored"}

            subscription = self.session.exec(
                select(Subscription)
                .where(Subscription.stripe_customer_id == stripe_customer_id)
                .where(Subscription.status == SubscriptionStatus.incomplete)
            ).first()

            if not subscription:
                return {"status": "ignored"}

            subscription.stripe_subscription_id = stripe_sub_id
            subscription.status = SubscriptionStatus.active
            subscription.updated_at = datetime.utcnow()

            self.session.add(subscription)
            self.session.commit()
            return {"status": "success"}

        # -------------------------------------------------
        # Subscription lifecycle (created / updated / deleted)
        # -------------------------------------------------
        if event_type.startswith("customer.subscription"):
            stripe_sub_id = data["id"]

            subscription = self.session.exec(
                select(Subscription)
                .where(Subscription.stripe_subscription_id == stripe_sub_id)
            ).first()

            if not subscription:
                return {"status": "ignored"}

            subscription.status = SubscriptionStatus(data["status"])
            subscription.started_at = datetime.fromtimestamp(
                data["current_period_start"]
            )
            subscription.ends_at = datetime.fromtimestamp(
                data["current_period_end"]
            )
            subscription.updated_at = datetime.utcnow()

            self.session.add(subscription)
            self.session.commit()
            return {"status": "success"}

        # -------------------------------------------------
        # Payment failed
        # -------------------------------------------------
        if event_type == "invoice.payment_failed":
            stripe_sub_id = data.get("subscription")
            if not stripe_sub_id:
                return {"status": "ignored"}

            subscription = self.session.exec(
                select(Subscription)
                .where(Subscription.stripe_subscription_id == stripe_sub_id)
            ).first()

            if subscription:
                subscription.status = SubscriptionStatus.past_due
                subscription.updated_at = datetime.utcnow()
                self.session.add(subscription)
                self.session.commit()

            return {"status": "success"}

        # -------------------------------------------------
        # Invoice paid (renewal success)
        # -------------------------------------------------
        if event_type == "invoice.paid":
            stripe_sub_id = data.get("subscription")
            if not stripe_sub_id:
                return {"status": "ignored"}

            subscription = self.session.exec(
                select(Subscription)
                .where(Subscription.stripe_subscription_id == stripe_sub_id)
            ).first()

            if subscription:
                subscription.status = SubscriptionStatus.active
                subscription.updated_at = datetime.utcnow()
                self.session.add(subscription)
                self.session.commit()

            return {"status": "success"}

        return {"status": "ignored"}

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

    def create_product(self, creator: AuthorProfile):
        existed_product = self.session.exec(
            select(CreatorProduct)
            .where(CreatorProduct.creator_id == creator.public_id)
        ).first()
        
        if existed_product: return existed_product
        
        product = stripe.Product.create(
            name=f"Subscription to {creator.name}",
            description="Creator subscription on Feedple",
        )

        creator_product = CreatorProduct(
            creator_id=creator.public_id, 
            stripe_product_id=product.id,
        )
        self.session.add(creator_product)
        self.session.commit()
        self.session.refresh(creator_product)
        return creator_product 
    
    def create_price(self, creator_product: CreatorProduct, plan: SubscriptionPlan):
        # Currencies with 0 decimal places according to Stripe
        ZERO_DECIMALS = {"JPY", "KRW", "VND"}

        def to_unit_amount(amount: float, currency: str) -> int:
            if currency.upper() in ZERO_DECIMALS:
                return int(round(amount))
            return int(round(amount * 100))
        
        existed_price = self.session.exec(
            select(CreatorPrice).where(
                CreatorPrice.product_id == creator_product.id,
                CreatorPrice.interval == plan.interval,
            )
        ).first()

        if existed_price: return existed_price 
        INTERVAL_MAP = {
            "annual": "year",
            "yearly": "year",
            "monthly": "month",
        }

        interval = INTERVAL_MAP.get(plan.interval, plan.interval)

        stripe_price = stripe.Price.create(
            product=creator_product.stripe_product_id,
            unit_amount=to_unit_amount(
                amount=float(plan.price), 
                currency=plan.currency.lower()
            ),
            currency=plan.currency.lower(),
            recurring={"interval": interval},
        )

        creator_price = CreatorPrice(
            product_id=creator_product.id,
            subscription_plan_id=plan.id,
            stripe_price_id=stripe_price.id,
            interval=plan.interval,
            amount=plan.price
        )

        self.session.add(creator_price)
        self.session.commit()
        return creator_price

    def enable_payment(self, plans: Plans):
        creator = self.get_creator()
        if not creator or not creator.stripe_account_id:
            raise HTTPException(status_code=404, detail="Creator not found")
        
        if creator.stripe_status != StripeStatus.active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your Stripe account is not fully activated. Please reconnect your Stripe account to enable payments."
            )
        
        creator_product = self.create_product(creator=creator)
        
        created_plans: List[SubscriptionPlan] = []

        free_plan = plans.free

        for benefit in free_plan.benefits:
            plan_benefit = SubscriptionBenefit(
                creator_id=creator.public_id,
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
                    SubscriptionPlan.name == plan.name,
                )
            ).first()

            if existing:
                continue

            # Create SubscriptionPlan
            new_plan = SubscriptionPlan(
                name=plan.name,     # Monthly / Annual
                price=float(plan.price),
                interval=plan.name.lower(),               # monthly / annual
                creator_id=creator_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

            self.session.add(new_plan)
            self.session.flush()  # ensures plan.id is available

            self.create_price(
                creator_product=creator_product,
                plan=new_plan,
            )           

            # Attach benefits
            for benefit in benefits:
                plan_benefit = SubscriptionBenefit(
                    creator_id=creator.public_id,
                    plan_id=new_plan.id,
                    description=benefit,
                    is_paid=True,
                )
                self.session.add(plan_benefit)

            created_plans.append(new_plan)

        self.session.commit()
        self.enable_monetization(creator=creator)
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
        
        conditions = [
            Subscription.creator_id == creator.public_id,
            Subscription.status == SubscriptionStatus.active,
            Subscription.plan_type != SubscriptionPlanType.free,
        ]

        # Only add this condition if the user is logged in
        if self.current_user:
            conditions.append(Subscription.user_id == self.current_user.sub)

        statement = select(Subscription).where(*conditions)
        result = self.session.exec(statement).first()
        
        if result:
            raise HTTPException(
                status_code=403,
                detail="You are already subscribed to this creator"
            )
        account_status: dict = self.get_account_status(author_handle=author_handle)
        self._validate_creator_account(account_status=account_status)
        return account_status
    
    def get_creator_price(
        self,
        creator_id: uuid.UUID,
        interval: str,  # "month" or "year"
    ) -> CreatorPrice | None:
        stmt = (
            select(CreatorPrice)
            .join(CreatorProduct)
            .where(
                CreatorProduct.creator_id == creator_id,
                CreatorPrice.interval == interval,
            )
        )

        return self.session.exec(stmt).first()
    
    def create_subscription_intent(
        self,
        creator_id: uuid.UUID,
        plan_id: int,
    ):
        user = self.session.exec(
            select(User).where(User.public_id == self.current_user.sub)
        ).first()

        if not user:
            raise ValueError("User not found")
        
        # Check if there's already a subscription for this user & plan
        subscription = self.session.exec(
            select(Subscription)
            .where(
                Subscription.user_id == user.public_id,
                Subscription.creator_id == creator_id,
                # Subscription.plan_id == plan_id,
            )
        ).first()

        if subscription and subscription.stripe_customer_id:
            # Already exists, return it
            return subscription

        # Create Stripe customer
        customer = stripe.Customer.create(
            email=user.contact,
            name=user.full_name,
            metadata={
                "user_id": str(user.public_id),
                "creator_id": str(creator_id),
                "plan_id": str(plan_id),
            },
        )
        customer_id = customer.id
        if not subscription:
            # Create local subscription (INTENT)
            subscription = Subscription(
                user_id=user.public_id,
                creator_id=creator_id,
                plan_id=plan_id,
                plan_type=SubscriptionPlanType.paid,
                tier=SubscriptionTier.premium,
                status=SubscriptionStatus.incomplete,
                stripe_customer_id=customer_id,
            )

            self.session.add(subscription)
        else:
            # Update existing subscription with stripe_customer_id
            subscription.stripe_customer_id = customer.id
            self.session.add(subscription)

        self.session.commit()
        self.session.refresh(subscription)

        # (Optional) attach subscription metadata to customer
        stripe.Customer.modify(
            customer_id,
            metadata={
                "last_subscription_id": str(subscription.id),
            },
        )

        return subscription


    def create_checkout_session(self, data: CheckoutSessionRequest):
        creator = self.session.exec(
            select(AuthorProfile)
            .where(AuthorProfile.handle == data.author_handle)
        ).first()

        if not creator:
            raise ValueError("Creator is not found")
            
        price = self.get_creator_price(
            creator_id=creator.public_id,
            interval=data.interval,
        )
        
        if not price:
            raise HTTPException(404, "Subscription plan not found")

        stripe_price_id = price.stripe_price_id
        stripe_account_id = creator.stripe_account_id
        
        try:
            subscription = self.create_subscription_intent(
                plan_id=price.subscription_plan_id,
                creator_id=creator.public_id
            )
            checkout_session = stripe.Subscription.create(  
                #payment_method_types=["card"],
                customer=subscription.stripe_customer_id,
                # subscription_data = {
                #     "application_fee_percent": APPLICATION_FEE_TAX,
                #     "transfer_data": {
                #         "destination": stripe_account_id,
                #     },
                # },
                items = [
                    {
                        "price": stripe_price_id,
                        "quantity": 1,
                    },
                ],
                # mode = "subscription",
                # success_url = f"https://{creator.handle}.{ROOT_DOMAIN}/subscribe/complete?session_id={{CHECKOUT_SESSION_ID}}",
                # cancel_url = f"https://{creator.handle}.{ROOT_DOMAIN}",
                # expand=["latest_invoice.payment_intent"],
                # mode='subscription', 
                payment_behavior='default_incomplete',
                payment_settings={'save_default_payment_method': 'on_subscription'},
                billing_mode={'type': 'flexible'},
            )

            subscription = stripe.Subscription.retrieve(
                checkout_session.id,
                
                expand=['latest_invoice.confirmation_secret']
            )


            return {
                "clientSecret":  subscription.latest_invoice.confirmation_secret.client_secret,
                "subscriptionId": checkout_session.id,
            }

        except stripe.error.StripeError as e:
            print(str(e))
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            print(str(e))
            raise HTTPException(status_code=400, detail=str(e))
    
    def subscribe_free_plan(self, author_handle: str):
        creator = self.get_creator(handle=author_handle)
        if not creator:
            raise ValueError("Creator not found")

        statement = (
            select(Subscription)
            .where(
                Subscription.creator_id == creator.public_id,
                Subscription.user_id == self.current_user.sub,
            )
        )

        subscription = self.session.exec(statement).first()

        # CASE 1: Subscription already exists
        if subscription:
            if subscription.status == SubscriptionStatus.active:
                return subscription
            else:
                subscription.status = SubscriptionStatus.active
                subscription.plan_type = SubscriptionPlanType.free
                subscription.tier = SubscriptionTier.basic
                subscription.ends_at = None

                self.session.add(subscription)
                self.session.commit()

            return {
                "status": "active",
                "plan": "free",
                "already_subscribed": True,
            }

        # CASE 2: Create new free subscription
        subscription = Subscription(
            creator_id=creator.public_id,
            user_id=self.current_user.sub, 
            status=SubscriptionStatus.active,
            tier=SubscriptionTier.basic,
            plan_type=SubscriptionPlanType.free,
            ends_at=None,
        )

        self.session.add(subscription)
        self.session.commit()

        return {
            "status": "active",
            "plan": "free",
            "already_subscribed": False,
        }
