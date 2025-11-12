from django.db import models

class Message(models.Model):
    email = models.EmailField(max_length=254, blank=False, null=False)
    phone = models.CharField(max_length=11, blank=False, null=False)
    text = models.CharField(max_length=200, blank=False, null=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.email} - {self.phone}"