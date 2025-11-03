from fastapi_mail import (
    FastMail, MessageType,
    MessageSchema, ConnectionConfig
)
from starlette.responses import JSONResponse
from pydantic import SecretStr, EmailStr
from core.settings import settings

MAIL_USERNAME = settings.MAIL_USERNAME
MAIL_FROM= settings.MAIL_FROM
MAIL_PASSWORD = settings.MAIL_PASSWORD
MAIL_PORT = settings.MAIL_PORT
MAIL_SERVER = settings.MAIL_SERVER


config = ConnectionConfig(
    MAIL_USERNAME=MAIL_USERNAME,
    MAIL_FROM=MAIL_FROM,
    MAIL_PASSWORD=SecretStr(MAIL_PASSWORD),
    MAIL_PORT=int(MAIL_PORT),
    MAIL_SERVER=MAIL_SERVER,
    MAIL_SSL_TLS=False,
    MAIL_STARTTLS=True,
)

class MailService:
    
    @staticmethod
    async def verify_account(email_to: EmailStr, subject: str, otp_code: str) -> JSONResponse:
        
        template = f"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>Kaitab Verification Code</title>
            </head>
            <body style="margin:0; padding:0; background:#0d0d0f; font-family:'Plus Jakarta Sans','Inter',sans-serif;">

            <table width="100%" border="0" cellspacing="0" cellpadding="0" style="padding:48px 0;">
            <tr>
                <td align="center">

                <table width="460" cellpadding="0" cellspacing="0" border="0" style="
                    background:#161618;
                    border-radius:20px;
                    padding:40px 36px;
                    border:1px solid rgba(255,255,255,0.05);
                    box-shadow:0 0 40px rgba(236,72,153,0.10);
                    text-align:center;
                ">

                    <tr>
                    <td style="font-size:30px; font-weight:700; color:#ffffff; padding-bottom:10px;">
                        Confirm Your Email
                    </td>
                    </tr>

                    <tr>
                    <td style="font-size:15px; color:#9ca3af; line-height:26px; padding-bottom:36px;">
                        Thanks for signing up to 
                        <span style="color:#ec4899; font-weight:600;">Kaitab</span>.  
                        Please enter the verification code below to continue.
                    </td>
                    </tr>

                    <tr>
                    <td>
                        <div style="
                        font-size:46px;
                        font-weight:700;
                        letter-spacing:14px;
                        color:#fff;
                        padding:18px 0;
                        border-radius:14px;
                        background:linear-gradient(90deg, #7c3aed40, #ec4899aa);
                        backdrop-filter:blur(6px);
                        border:1px solid rgba(255,255,255,0.08);
                        ">
                        {otp_code}
                        </div>
                    </td>
                    </tr>

                    <tr>
                    <td style="padding-top:34px; font-size:14px; color:#9ca3af; line-height:24px;">
                        This code is valid for only <span style="color:#ffffff;">10 minutes</span>.
                        <br>
                        If you did not request this email, you can safely ignore it.
                    </td>
                    </tr>

                    <tr>
                    <td style="padding-top:40px; font-size:14px; color:#9ca3af;">
                        With appreciation,<br>
                        <span style="color:#ffffff; font-weight:600;">The Kaitab Team</span>
                    </td>
                    </tr>

                </table>

                </td>
            </tr>
            </table>

            </body>
            </html>
        """
        message = MessageSchema(
            subject=subject,
            recipients=[email_to],
            subtype=MessageType.html,
            body=template
        )
        fm = FastMail(config)
        await fm.send_message(message)
        return JSONResponse(status_code=200, content={"message": "email has been sent"})
   



    @staticmethod
    async def reset_password(email_to: EmailStr, subject: str, reset_link: str) -> JSONResponse:
        
        template = f"""
            <html>
            <body style="font-family: Arial, sans-serif; background-color:#f9f9f9; padding:20px;">
                <div style="max-width: 600px; margin: auto; background: #ffffff; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); padding: 20px;">
                <h2 style="color: #FF5733; text-align: center;">Password Reset Request</h2>
                <p style="font-size: 16px; color: #333;">Hello,</p>
                <p style="font-size: 16px; color: #333;">
                    we received a request to reset your password. click the link below to set a new password:
                </p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_link}" style="background-color: #FF5733; color: #ffffff; padding: 15px 25px; text-decoration: none; border-radius: 5px; font-size: 16px;">Reset Password</a>
                </div>
                <p style="font-size: 14px; color: #666;">if you did not request a password reset, please ignore this email or contact support if you have questions.</p>
                <hr style="margin: 20px 0; border: none; border-top: 1px solid #ddd;">
                <p style="font-size: 12px; color: #999; text-align: center;">&copy; 2025 your marketmosaic. all rights reserved.</p>
                </div>
            </body>
            </html>
        """
        message = MessageSchema(
            subject=subject,
            recipients=[email_to],
            subtype=MessageType.html,
            body=template
        )
        fm = FastMail(config)
        await fm.send_message(message)
        return JSONResponse(status_code=200, content={"message": "Password Reset email has been send"})