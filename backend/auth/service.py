from sqlmodel import Session, select
from .schemas import UserCreate, UserRequestOtp, OneTimePassword, UserRequestLogin, AuthFlowRequest, UserContact, ChangedPasswords
from .models import User, SignupOtp, ForgotPasswordOtp
from ..auth import utils
from ..exceptions import BaseAppException
import datetime
from .config import IS_PRODUCTION

class AuthService:
    def __init__(self, session: Session):
        self.session = session
    
    def generate_auth_flow_jwt(self, authFlow: AuthFlowRequest):
        jwt = utils.create_jwt_token(payload={
            "flow_type": authFlow.flowType,
            "contact": authFlow.contact,
            "step": authFlow.step
        })
        jwt_dict = cookie_settings = {
            "key": "auth_flow",
            "value": jwt,
            "httponly": True,
            "secure": IS_PRODUCTION,  # False for local development
            "domain": "localhost",
            "samesite": "strict",
            "path": "/",
        }

        return jwt
        
    def signup_user(self, data: UserCreate):
        statement = select(User).where(User.contact == data.contact)
        existing_user = self.session.exec(statement).first()
        if existing_user:
            raise BaseAppException(
                message="An error occurred",
                errors=[{
                    "field": "contact",
                    "message": f"User with the {existing_user.contact_type} already exists."
                }]
            )

        hashed_pswd = utils.hash_password(data.password)
        num_otp, hashed_otp = utils.generate_otp()
        user = User(contact=data.contact, hashed_password=hashed_pswd)

        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        
        if user.id is None:
            raise ValueError("An unexpected error, occured, user is not found")
        
        otp = SignupOtp(hashed_otp=hashed_otp, user_uuid=user.public_id)
        self.session.add(otp)
        self.session.commit()
        self.session.refresh(otp)
        
        # Send OTP to user's email or phone
        print(f"OTP sent to {data.contact}: {num_otp}")
        
        return user
    
    def send_signup_otp(self, user: UserRequestOtp):
        statement = select(User).where(User.contact == user.contact)
        existing_user = self.session.exec(statement).first()
        if existing_user is None:
            raise ValueError("User not found.")
            
        if existing_user.is_verified:
            raise ValueError("User is already verified.")
        
          # Lock the SignupOtp row for update
        otp_stmt = (
            select(SignupOtp)
            .where(SignupOtp.user_uuid == existing_user.public_id)
            .with_for_update()
        )
        existing_otp = self.session.exec(otp_stmt).first()
        if not existing_otp:
            raise ValueError("OTP not found. Expired session, please login")
        
        if not existing_otp.can_resend:
            raise ValueError("You can only request new otp after 3 minutes, Please check your inbox again")        
        
        # I need to reset the resend_count, or just deleted the otp table after some time
        if existing_otp.resend_count >= 11:
            raise ValueError("Too many attempts, please try again letter")
                
        num_otp, hashed_otp = utils.generate_otp()
        
        existing_otp.hashed_otp = hashed_otp
        existing_otp.triggered_update() 

        self.session.add(existing_otp)
        self.session.commit()
        self.session.refresh(existing_otp)

        # Send OTP to user's email or phone
        print(f"OTP sent to {user.contact}: {num_otp}")
        return existing_user
    
    def verify_signup_otp(self, otp: OneTimePassword):
        user_statement = select(User).where(User.contact == otp.contact) # of user
        user = self.session.exec(user_statement).first()
        
        if user is None:
            raise ValueError("User not found.")
        
        if user.is_verified:
            raise ValueError(f"The {user.contact_type} is already verified.")
            
        statement = select(SignupOtp).where(SignupOtp.user_uuid == user.public_id)
        existing_otp = self.session.exec(statement).first()
        
        if not existing_otp:
            raise ValueError("OTP not found.")
        
        if existing_otp.is_expired:
            raise ValueError("OTP has expired. Please sign in again")
        
        if existing_otp.attempts > 3:
            raise ValueError("Maximum attempts reached. Please request a new OTP.")
        
        if not utils.verify_password(otp.otp_code, existing_otp.hashed_otp):
            existing_otp.attempts += 1
            self.session.commit()
            raise ValueError("Invalid OTP.")
        
        # Mark user as verified, and delete his otp table 
        user.is_verified = True
        self.session.commit()
        self.session.refresh(user)
        
        return user
    
    def get_user_access_token(self, credentials: UserRequestLogin):
        statement = select(User).where(User.contact == credentials.contact)
        user = self.session.exec(statement).first()
        
        if user is None:
            raise ValueError('Invalid details, user not found')
        
        if not utils.verify_password(credentials.password, user.hashed_password):
            raise ValueError('Invalid password, check and try again')
        
        if not user.is_verified or not user.is_profile_complete:
            return user, {}
        
        jwt_token = utils.create_access_token(user.id)
        
        # 24 hours For now, next to change 
        exp_date = datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        
        token_dict = {
            'key': "access_token",
            'value': jwt_token,
            'max_age': 3600,
            'httponly': True,
            'secure': False,  # Set to False for local development
            'expires': exp_date.strftime("%a, %d-%b-%Y %H:%M:%S GMT"),
            'domain': "localhost",
            'samesite': "strict",
            'path': "/"
        }
        
        return user, token_dict
    
    def forgot_password_request(self, user_contact: UserContact):
        statement = select(User).where(User.contact == user_contact.contact)
        user = self.session.exec(statement).first()
        
        if user is None:
            raise ValueError("User is not found.")
        
        statement = select(ForgotPasswordOtp).where(ForgotPasswordOtp.user_uuid == user.public_id)
        existing_otp = self.session.exec(statement).first()
        
        # I need to reset the resend_count, or just deleted the otp table after 24 hours
        if existing_otp and existing_otp.resend_count >= 7:
            raise ValueError("Maximum attempts reached. Please try again after 24 hours")
            
        num_otp, hashed_otp = utils.generate_otp()
        
        otp = ForgotPasswordOtp(hashed_otp=hashed_otp, user_uuid=user.public_id)
        otp.triggered_update()
        self.session.add(otp)
        self.session.commit()
        self.session.refresh(otp)
        
        # Send OTP to user's email or phone
        print(f"OTP sent to {user.contact}: {num_otp}")
        return user

    def send_forgot_password_otp(self, user_contact: UserContact):
        statement = select(User).where(User.contact == user_contact.contact)
        existing_user = self.session.exec(statement).first()
        if existing_user is None:
            raise ValueError("User not found.")
            
        statement = select(ForgotPasswordOtp).where(ForgotPasswordOtp.user_uuid == existing_user.public_id)
        existing_otp = self.session.exec(statement).first()
        
        if not existing_otp:
            raise ValueError("OTP not found.")
        
        # I need to reset the resend_count, or just deleted the otp table after 24 hours
        if existing_otp.resend_count >= 7:
            raise ValueError("Maximum attempts reached. Please try again after 24 hours.")
        
        if not existing_otp.can_resend:
            raise ValueError("Please check your inbox and use the OTP codes")
        
        num_otp, hashed_otp = utils.generate_otp()
        
        existing_otp.hashed_otp = hashed_otp
        existing_otp.triggered_update()
        self.session.add(existing_otp)
        self.session.commit()
        self.session.refresh(existing_otp)
        
        # Send OTP to user's email or phone
        print(f"OTP sent to {user_contact.contact}: {num_otp}")
        return existing_user
    
    def verify_forgot_password_otp(self, otp: OneTimePassword):
        user_statement = select(User).where(User.contact == otp.contact) # of user
        user = self.session.exec(user_statement).first()
        
        if user is None:
            raise ValueError("User not found.")
        
        statement = select(ForgotPasswordOtp).where(ForgotPasswordOtp.user_uuid == user.public_id)
        existing_otp = self.session.exec(statement).first()
        
        if not existing_otp:
            raise ValueError("OTP not found.")
        
        if existing_otp.is_expired:
            raise ValueError("OTP has expired. Please log in")
        
        if existing_otp.attempts > 3:
            raise ValueError("Maximum attempts reached. Please request a new OTP.")
        
        if not utils.verify_password(otp.otp_code, existing_otp.hashed_otp):
            existing_otp.attempts += 1
            self.session.commit()
            raise ValueError("Invalid OTP.")
        
        # Mark user as verified if not verified account, and delete his otp table 
        user.is_verified = True
        self.session.commit()
        self.session.refresh(user)
        
        jwt_token = utils.create_access_token(user.public_id)
        
        # Only available in the page
        token_dict = {
            'key': "reset_pswd_token",
            'value': jwt_token,
            'httponly': True,
            'secure': False,  # Set to False for local development
            'domain': "localhost",
            'samesite': "strict",
            'path': "/"
        }
        
        return user, token_dict
         
    def reset_new_password(self, token: str, new_password: ChangedPasswords):
        try:
            payload = utils.decodedJWT(token)
            if payload is None:
                raise ValueError('An unexped error occured')    
            
            value = payload.get('sub')
            public_id = int(value)
            
            user_statement = select(User).where(User.public_id == public_id) # of user
            user = self.session.exec(user_statement).first()
            
            if user is None:
                raise ValueError('User is ot found')   
            
            hashed_pswd = utils.hash_password(new_password.password)
            user.hashed_password = hashed_pswd
            
            self.session.add(user)
            self.session.commit()
            self.session.refresh(user)
            
            return user            
        except:
            return None