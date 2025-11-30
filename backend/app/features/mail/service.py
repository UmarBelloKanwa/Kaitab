from tempfile import template
from fastapi_mail import (
    FastMail, MessageType,
    MessageSchema, ConnectionConfig
)
from starlette.responses import JSONResponse
from pydantic import SecretStr, EmailStr
from app.core.settings import settings
from app.core.config import IS_RENDER, EMAIL_API_URL
from .schema import EmailMessage, Receiver, Sender
import requests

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
    async def send_verify_otp_email(email_to: EmailStr, subject: str, otp_code: str) -> JSONResponse:
        template = MailService.get_otp_template(otp_code)

        if IS_RENDER: # Because in render, I am using external email service, so it will not block my smtp connections
            receiver = Receiver(email=email_to, subject=subject, template=template)
            sender = Sender(
                mail_from=MAIL_FROM, 
                username=MAIL_USERNAME, 
                password=MAIL_PASSWORD, 
                port=int(MAIL_PORT), 
                server=MAIL_SERVER, 
                ssl_tls=False, 
                starttls=True
            )
            email_message = EmailMessage(sender=sender, receiver=receiver)
            email_data = email_message.model_dump()
            
            try:
                response = requests.post(EMAIL_API_URL, json=email_data, timeout=10)
                response.raise_for_status()
                return JSONResponse(
                    status_code=200,
                    content={"message": "Email has been sent via external email service"}
                )
            except requests.RequestException as e:
                return JSONResponse(
                    status_code=500,
                    content={"error": f"Failed to send email via API: {str(e)}"}
                )
            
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
    def get_otp_template(otp_code: str)-> str:
        return f"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>Feedple Verification Code</title>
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
                        You’re almost there. Enter the verification code below to continue with your action on
                        <span style="color:#ec4899; font-weight:600;">Feedple</span>.  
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
                        <span style="color:#ffffff; font-weight:600;">The Feedple Team</span>
                    </td>
                    </tr>

                </table>

                </td>
            </tr>
            </table>

            </body>
            </html>
        """
