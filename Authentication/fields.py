# Authentication/fields.py
from django.db import models
from django.conf import settings
from cryptography.fernet import Fernet
from django.utils.encoding import force_bytes, force_str

class EncryptedCharField(models.CharField):
    """
    A custom field that encrypts data before saving to the database
    and decrypts it when retrieving.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize Fernet with the FERNET_KEY from settings
        self.fernet = Fernet(force_bytes(settings.FERNET_KEY))

    def from_db_value(self, value, expression, connection):
        """Decrypt data when retrieving from the database."""
        if value is None:
            return value
        return force_str(self.fernet.decrypt(force_bytes(value)))

    def to_python(self, value):
        """Decrypt data when converting to Python object."""
        if value is None:
            return value
        if isinstance(value, bytes):
            return force_str(self.fernet.decrypt(value))
        return value

    def get_prep_value(self, value):
        """Encrypt data before saving to the database."""
        if value is None:
            return value
        return force_str(self.fernet.encrypt(force_bytes(value)))