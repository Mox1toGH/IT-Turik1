from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class CustomUserManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields['role'] = 'admin'
        return super().create_superuser(username, email=email, password=password, **extra_fields)


class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('team', 'Team Member'),
        ('jury', 'Jury'),
        ('organizer', 'Organizer'),
    )
    GENDER_CHOICES = (
        ('female', 'Female'),
        ('male', 'Male'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='team')
    needs_onboarding = models.BooleanField(default=False)
    full_name = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    city = models.CharField(max_length=100, blank=True)
    school_name = models.CharField(max_length=255, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    school_grade = models.CharField(max_length=2, blank=True)
    benefits = models.JSONField(default=list, blank=True)
    benefits_other = models.CharField(max_length=500, blank=True)
    contact_discord = models.CharField(max_length=100, blank=True)
    contact_telegram = models.CharField(max_length=100, blank=True)
    discovery_source = models.JSONField(default=list, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    email = models.EmailField(unique=True)
    google_calendar_token = models.JSONField(blank=True, null=True)
    google_calendar_connected = models.BooleanField(default=False)

    objects = CustomUserManager()

    def __str__(self):
        return self.username


class RoleActivationCode(models.Model):
    code = models.CharField(max_length=24, unique=True, db_index=True)
    role = models.CharField(max_length=20, choices=User.ROLE_CHOICES)
    is_used = models.BooleanField(default=False)
    is_revoked = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_role_activation_codes',
    )
    used_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='used_role_activation_codes',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        indexes = [
            models.Index(fields=['role', 'is_used'], name='role_code_role_used_idx'),
        ]

    def __str__(self):
        return f'{self.role}:{self.code}:{self.is_used}'
