# accounts/utils/email_service.py
"""
ماژول ارسال ایمیل تأیید امن
- تولید کد عددی کریپتوگرافیک با استفاده از secrets
- هش کردن کد با hash های جنگو (make_password / check_password)
- تولید توکن امضاشده و زمان‌دار با django.core.signing (برای لینک‌های تأیید)
- توابع کمکی برای ساخت/ارسال/بررسی کد یا توکن

نکته: این ماژول تنها تولید/ارسال و بررسی را انجام می‌دهد.
شما باید فیلدی در مدلِ کاربر یا پروفایل (مثلاً verification_code_hash و verification_code_sent_at)
برای ذخیرهٔ هشِ کد و زمانِ ارسال تعریف کنید و هنگام تأیید، از توابع verify_* استفاده کنید.
"""

from __future__ import annotations

import secrets
import string
import typing as t
from datetime import datetime, timezone

from django.conf import settings
from django.core.mail import send_mail
from django.core import signing
from django.utils import timezone as dj_timezone
from django.contrib.auth.hashers import make_password, check_password

# تنظیمات پیش‌فرض (می‌توانید در settings.py مقداردهی کنید)
DEFAULT_CODE_LENGTH = getattr(settings, "VERIFICATION_CODE_LENGTH", 6)
DEFAULT_TOKEN_MAX_AGE = getattr(settings, "VERIFICATION_TOKEN_MAX_AGE", 60 * 60 * 24)  # ثانیه (مثلاً 24 ساعت)
SIGNING_SALT = getattr(settings, "VERIFICATION_SIGNING_SALT", "accounts-verification-salt")
FROM_EMAIL = getattr(settings, "DEFAULT_FROM_EMAIL", None)


def generate_verification_code(length: int = DEFAULT_CODE_LENGTH) -> str:
    """
    تولید یک کد عددی امن (cryptographically secure).
    از secrets.choice روی مجموعه ارقام استفاده می‌کنیم.
    """
    if length <= 0:
        raise ValueError("length must be a positive integer")
    digits = string.digits
    return "".join(secrets.choice(digits) for _ in range(length))


def hash_verification_code(code: str) -> str:
    """
    هش کردن کد با استفاده از هشِ پیش‌فرضِ جنگو (PBKDF2 / Argon2 بسته به تنظیمات).
    این مقدار را در دیتابیس ذخیره کنید (هرگز کدِ خام را نگه ندارید).
    """
    return make_password(code)  # uses django's configured password hasher


def verify_hashed_code(code: str, hashed: str) -> bool:
    """
    بررسی اینکه کد ورودی با هشِ ذخیره‌شده مطابقت دارد یا خیر.
    """
    return check_password(code, hashed)


def make_verification_token(user_id: t.Union[int, str], extra: t.Optional[dict] = None) -> str:
    """
    تولید توکن امضاشده با زمان (timestamped signed token).
    محتوا شامل user_id و در صورت نیاز داده‌های اضافی است.
    از django.core.signing.dumps استفاده می‌کنیم تا بتوانیم بعداً با max_age بررسی کنیم.
    """
    payload = {"user_id": str(user_id)}
    if extra:
        payload.update(extra)
    # dumps از توقیع و timestamp استفاده می‌کند (loads با max_age قابل بررسی است)
    return signing.dumps(payload, salt=SIGNING_SALT)


def verify_verification_token(token: str, max_age: int = DEFAULT_TOKEN_MAX_AGE) -> dict:
    """
    بارگذاری و بررسی توکن با محدودیت سنی.
    در صورت معتبر بودن، payload برگردانده می‌شود.
    در غیر اینصورت استثنا (BadSignature یا SignatureExpired) پرتاب می‌شود.
    """
    return signing.loads(token, salt=SIGNING_SALT, max_age=max_age)


def send_verification_email(
    user,
    *,
    code: t.Optional[str] = None,
    use_link: bool = False,
    token_max_age: int = DEFAULT_TOKEN_MAX_AGE,
    subject: str = "Email Verification",
    message_prefix: str = "Your verification code is:",
) -> dict:
    """
    ارسال ایمیل تأیید.
    پارامترها:
    - user: آبجکت کاربر (باید attribute email و id داشته باشد)
    - code: در صورت ارسال کد خام از بیرون، از آن استفاده می‌کنیم؛ در غیر این‌صورت کد تولید می‌شود.
    - use_link: اگر True باشد به‌جای/همراهِ کد، یک لینک تأیید (توکن‌دار) ساخته و ارسال می‌کنیم.
    برگشتی: dict شامل فیلدهای مفید (code (خام), code_hash, token (در صورت ساخته شدن)).
    -------------------------------------------------------------------------------
    امنیت:
    - هشِ کد را در مدل ذخیره کنید (مثلاً user.profile.verification_code_hash = returned['code_hash'])
    - زمانِ ارسال را ذخیره کنید تا امکان منقضی‌سازیِ سمت‌سرور هم داشته باشید.
    - هرگز کد را در لاگ‌ها ننویسید در محیط تولید.
    """
    if not getattr(user, "email", None):
        raise ValueError("user must have an email attribute")

    # تولید کد امن در صورت عدم وجود
    if code is None:
        code = generate_verification_code()

    code_hash = hash_verification_code(code)

    token = None
    link = None
    if use_link:
        token = make_verification_token(user_id=getattr(user, "id", ""), extra={"purpose": "email_verification"})
        # اگر می‌خواهید لینکی بسازید، URL پایه را در settings نگه دارید یا frontend را بدانید.
        base_url = getattr(settings, "VERIFICATION_BASE_URL", None)
        if base_url:
            # مثال: https://example.com/accounts/verify-email/?token=<token>
            link = f"{base_url.rstrip('/')}/?token={token}"
        # اگر base_url ست نشده، فقط token را برمی‌گردانیم و می‌توانید در فرانت‌اند استفاده کنید.

    # Compose message (plain text). اگر نیاز به html دارید، می‌توانید send_mail alternatives را استفاده کنید.
    if use_link and link:
        message = f"برای تأیید ایمیل خود از این لینک استفاده کنید:\n\n{link}\n\nلینک تا {token_max_age} ثانیه معتبر است."
    elif use_link and token:
        message = f"برای تأیید ایمیل خود از این توکن استفاده کنید:\n\n{token}\n\nتوکن تا {token_max_age} ثانیه معتبر است."
    else:
        message = f"{message_prefix} {code}"

    # Subject می‌تواند سفارشی‌سازی شود
    send_mail(
        subject,
        message,
        FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )

    return {
        "code": code,
        "code_hash": code_hash,
        "token": token,
        "link": link,
        "sent_at": dj_timezone.now(),
    }


# مثال‌های کمک‌کننده برای نحوهٔ استفاده (در مستندات یا view های شما):
#
# 1) ارسال کد و ذخیرهٔ هش در پروفایل:
# result = send_verification_email(user)
# user.profile.verification_code_hash = result['code_hash']
# user.profile.verification_code_sent_at = result['sent_at']
# user.profile.save()
#
# 2) بررسی کد وارد شده توسط کاربر:
# is_ok = verify_hashed_code(submitted_code, user.profile.verification_code_hash)
# اگر نیاز به انقضای سمت‌سرور دارید، زمان ارسال را با زمان کنونی مقایسه کنید.
#
# 3) ارسال لینک تأیید:
# result = send_verification_email(user, use_link=True)
# اگر settings.VERIFICATION_BASE_URL ست باشد، لینک کامل در result['link'] خواهد بود.
#
# 4) بررسی توکن دریافتی از لینک:
# try:
#     payload = verify_verification_token(token)
#     user_id = payload['user_id']
#     # سپس کاربر را پیدا کرده و ایمیل را تأیید کنید
# except signing.SignatureExpired:
#     # توکن منقضی شده
# except signing.BadSignature:
#     # توکن نامعتبر


"""
in settings add this Fields

VERIFICATION_CODE_LENGTH = 6
VERIFICATION_TOKEN_MAX_AGE = 60 * 60 * 24  # 24 hours
VERIFICATION_SIGNING_SALT = "your-strong-random-salt"
VERIFICATION_BASE_URL = "https://example.com/accounts/verify-email"
DEFAULT_FROM_EMAIL = "no-reply@example.com"

"""

