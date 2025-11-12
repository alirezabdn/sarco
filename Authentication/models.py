from django.db import models
from django.contrib.auth.models import User
from cryptography.fernet import Fernet
from django.conf import settings
import base64

class EncryptedCharField(models.CharField):
    def __init__(self, *args, **kwargs):
        self.cipher_suite = Fernet(settings.FERNET_KEY)
        super().__init__(*args, **kwargs)

    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        try:
            return self.cipher_suite.decrypt(base64.urlsafe_b64decode(value)).decode()
        except Exception:
            return value

    def get_prep_value(self, value):
        if value is None:
            return value
        encrypted_value = self.cipher_suite.encrypt(value.encode())
        return base64.urlsafe_b64encode(encrypted_value).decode()

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    code_meli = EncryptedCharField(max_length=255)
    code_posti = EncryptedCharField(max_length=255)
    email = EncryptedCharField(max_length=255)

    def __str__(self):
        return self.user.username
