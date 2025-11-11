import random
from django.core.mail import send_mail
from django.core.cache import cache

def send_otp(email):
    otp = str(random.randint(100000, 999999))
    cache.set(f'otp_{email}', otp, timeout=300)
    send_mail(
        'رمز التحقق الخاص بك',
        f'رمز التحقق هو: {otp}',
        'hejaziaya954@gmail.com',
        [email],
        fail_silently=False,
    )
