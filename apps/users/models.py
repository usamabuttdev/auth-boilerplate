from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.users.managers import UserManager

class UserRole(models.TextChoices):
    ADMIN = 'ADMIN', 'Admin'
    MEMBER = 'MEMBER', 'Member'

class User(AbstractUser):
    """
    Custom User Model where email is the primary identifier.
    The username field is removed and roles are introduced for RBAC.
    """
    username = None
    email = models.EmailField('email address', unique=True)
    
    role = models.CharField(
        max_length=10,
        choices=UserRole.choices,
        default=UserRole.MEMBER,
        help_text='Designates the role and level of authorization for the user.'
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.email} ({self.role})"
