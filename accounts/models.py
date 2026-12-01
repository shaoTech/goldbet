
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    username = None
    email = None

    phone = models.CharField(max_length=20, unique=True)

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )

    is_suspended = models.BooleanField(default=False)

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.phone
