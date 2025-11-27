# accounts/utils/sms_service.py

from kavenegar import KavenegarAPI
from django.conf import settings
import random
import string


def generate_verification_code(length=6):
    return ''.join(random.choices(string.digits, k=length))


def send_verification_sms(phone_number, code=None):
    """
    ارسال پیامک تأیید
    """
    if code is None:
        code = generate_verification_code()

    api = KavenegarAPI(settings.KAVENEGAR_API_KEY)
    params = {
        'sender': '',   # خط ارسال‌کننده
        'receptor': phone_number,
        'message': f'کد تایید شما: {code}',
    }
    api.sms_send(params)

    return code
