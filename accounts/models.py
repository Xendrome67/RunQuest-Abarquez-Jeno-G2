from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator


class User(AbstractUser):
    """
    Custom User model with role-based access control.
    Roles: 'admin' and 'customer' (can be extended as needed)
    """
    class Role(models.TextChoices):
        ADMIN = 'admin', _('Admin')
        CUSTOMER = 'customer', _('Customer')

    email = models.EmailField(_('email address'), unique=True)
    role = models.CharField(
        _('role'),
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER,
    )
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    profile_photo = models.ImageField(
        _('profile photo'),
        upload_to='profile_photos/',
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_admin(self):
        return self.role == self.Role.ADMIN

    def is_customer(self):
        return self.role == self.Role.CUSTOMER

    def get_dashboard_url(self):
        """Return the appropriate dashboard URL based on user role."""
        if self.is_admin():
            return 'accounts:admin_dashboard'
        return 'accounts:customer_dashboard'


class Activity(models.Model):
    """
    Activity model for recording walks and jogs.
    Based on SDD: activity_type (WALK/JOG), start_time, end_time, duration_sec, distance_m
    """
    class ActivityType(models.TextChoices):
        WALK = 'walk', _('Walk')
        JOG = 'jog', _('Jog')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activities',
        verbose_name=_('user')
    )
    activity_type = models.CharField(
        _('activity type'),
        max_length=10,
        choices=ActivityType.choices,
    )
    start_time = models.DateTimeField(_('start time'))
    end_time = models.DateTimeField(_('end time'))
    duration_sec = models.PositiveIntegerField(
        _('duration (seconds)'),
        validators=[MinValueValidator(0)]
    )
    distance_m = models.DecimalField(
        _('distance (meters)'),
        max_digits=9,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('activity')
        verbose_name_plural = _('activities')
        ordering = ['-start_time']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F('start_time')),
                name='activity_end_after_start'
            ),
            models.CheckConstraint(
                condition=models.Q(duration_sec__gte=0),
                name='activity_duration_nonnegative'
            ),
            models.CheckConstraint(
                condition=models.Q(distance_m__gte=0),
                name='activity_distance_nonnegative'
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()} on {self.start_time.date()}"

    @property
    def duration_minutes(self):
        """Return duration in minutes."""
        return round(self.duration_sec / 60, 1)

    @property
    def distance_km(self):
        """Return distance in kilometers."""
        return round(float(self.distance_m) / 1000, 2)

    @property
    def pace_min_per_km(self):
        """Return pace in minutes per kilometer."""
        if self.distance_km > 0:
            return round(self.duration_minutes / self.distance_km, 2)
        return 0

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('accounts:activity_detail', kwargs={'pk': self.pk})