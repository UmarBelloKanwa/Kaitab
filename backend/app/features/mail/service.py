from tempfile import template
from fastapi_mail import (
    FastMail, MessageType,
    MessageSchema, ConnectionConfig
)
from starlette.responses import JSONResponse
from pydantic import SecretStr, EmailStr
from app.core.settings import settings
from app.core.config import IS_RENDER, EMAIL_API_URL
from .schema import SendEmailRequest, CustomConnectionConfig, CustomMessageSchema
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
    async def send_here(
        recipients: list[EmailStr], 
        subject: str, 
        message_type: MessageType,
        body: str | None = None
    ) -> JSONResponse:
        
        message = MessageSchema(
            subject=subject,
            recipients=recipients,
            subtype=message_type,
            body=body
        )
        fm = FastMail(config)
        await fm.send_message(message)
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "Email has been sent",
                "recipients": message.recipients
            }
        )
    

    @staticmethod
    async def send_over_api(
        recipients: list[EmailStr], 
        subject: str, 
        message_type: MessageType,
        body: str | None = None
    ):
      
        message = CustomMessageSchema(
            subject=subject,
            recipients=recipients,
            subtype=message_type,
            body=body
        )

        custom_config = CustomConnectionConfig(
            MAIL_USERNAME=MAIL_USERNAME,
            MAIL_FROM=MAIL_FROM,
            MAIL_PASSWORD=MAIL_PASSWORD,
            MAIL_PORT=int(MAIL_PORT),
            MAIL_SERVER=MAIL_SERVER,
            MAIL_SSL_TLS=False,
            MAIL_STARTTLS=True,
        )

        payload = SendEmailRequest(
            config=custom_config,
            message=message
        )

        payload_json = payload.model_dump()

        try:
            response = requests.post(EMAIL_API_URL, json=payload_json, timeout=10)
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
    
    @staticmethod
    async def send(
        recipients: list[EmailStr], 
        subject: str, 
        message_type: MessageType | None = None,
        body: str | None = None
    ):
        if IS_RENDER:
            return await MailService.send_over_api(
                subject=subject,
                recipients=recipients,
                message_type=message_type,
                body=body
            )

        return await MailService.send_here(
            recipients=recipients,
            subject=subject,
            message_type=message_type,
            body=body
        )


    @staticmethod
    async def send_verify_otp_email(email_to: EmailStr, subject: str, otp_code: str) -> JSONResponse:
        template = MailService.get_otp_template(otp_code)
        return await MailService.send(
            recipients=[email_to],
            subject=subject,
            message_type=MessageType.html,
            body=template
        )      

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
