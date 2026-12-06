import hashlib
import random
import string
import unicodedata


class Util:
    @staticmethod
    def encrypt_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def check_password(plain, stored_hash):
        return Util.encrypt_password(plain) == stored_hash

    @staticmethod
    def generate_password(length):
        characters = string.ascii_letters + string.digits + string.punctuation
        return "".join(random.choice(characters) for i in range(length))

    @staticmethod
    def generate_email(username):
        return f"{username}@american-hosptial.intranet"

    @staticmethod
    # Force int type
    def to_int(value):
        try:
            return int(value)
        except ValueError:
            return False

    @staticmethod
    def remove_accents(text):
        text = unicodedata.normalize("NFKD", text)
        clean_text = "".join([c for c in text if not unicodedata.combining(c)])
        return clean_text

    @staticmethod
    def username_base(firstname: str, last_name: str):
        base = Util.remove_accents(firstname[0] + last_name).lower()
        return "".join(base.split())
