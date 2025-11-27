import random
import string
from django.core.mail import send_mail
from django.conf import settings

def generate_verification_code(length=6):
    return ''.join(random.choices(string.digits, k=length))


def send_verification_email(user , code = None):

    if code is None:
        code = generate_verification_code()

    subject = "Email Verification Code"
    message = f"your verification code is {code}"
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )
    return code