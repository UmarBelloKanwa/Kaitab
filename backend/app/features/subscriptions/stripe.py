import stripe as strpe
from stripe import StripeClient
from app.core.config import STRIPE_SECRET_KEY

strpe.api_key = str(STRIPE_SECRET_KEY)

stripe = strpe

stripe_client = StripeClient(api_key=str(STRIPE_SECRET_KEY))
