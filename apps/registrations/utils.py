import io
import base64
import qrcode
from django.core.mail import send_mail
from django.conf import settings


def generate_qr_code_base64(ticket_data: str) -> str:
    """
    Generates a base64-encoded PNG image of a QR code containing ticket data.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(ticket_data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    binary_data = buffer.getvalue()
    base64_encoded = base64.b64encode(binary_data).decode('utf-8')
    return f"data:image/png;base64,{base64_encoded}"


def send_registration_confirmation_email(registration):
    """
    Sends an email confirmation to the attendee upon event registration.
    """
    subject = f"Registration Confirmed: {registration.event.title}"
    message = f"""
Dear {registration.user.get_full_name() or registration.user.username},

Congratulations! Your registration for "{registration.event.title}" has been confirmed.

Event Details:
- Title: {registration.event.title}
- Date & Time: {registration.event.start_time.strftime('%Y-%m-%d %H:%M %Z')}
- Location: {registration.event.location}
- Ticket Number: {registration.ticket_number}

You can present your QR Code ticket upon arrival for check-in.

Thank you for using EventHub!
"""
    recipient_list = [registration.user.email]
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@eventhub.com'),
            recipient_list=recipient_list,
            fail_silently=True
        )
    except Exception as e:
        # Logging or handling email failure without raising error
        print(f"Failed to send confirmation email: {e}")
