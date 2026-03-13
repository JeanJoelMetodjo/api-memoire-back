import random

def generate_otp():
    """Génère un OTP aléatoire de 6 chiffres."""
    return f"{random.randint(100000, 999999)}"