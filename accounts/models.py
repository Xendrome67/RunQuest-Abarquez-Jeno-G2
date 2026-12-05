from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta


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


class POI(models.Model):
    """
    Point of Interest model.
    Based on SDD: name, description, latitude, longitude, radius_m, qr_code, is_active
    """
    name = models.CharField(_('name'), max_length=100, unique=True)
    description = models.TextField(_('description'), max_length=500, blank=True)
    latitude = models.DecimalField(_('latitude'), max_digits=9, decimal_places=6)
    longitude = models.DecimalField(_('longitude'), max_digits=9, decimal_places=6)
    radius_m = models.PositiveSmallIntegerField(
        _('verification radius (meters)'),
        default=50,
        validators=[MinValueValidator(10), MaxValueValidator(500)],
        help_text=_('GPS verification radius between 10 and 500 meters')
    )
    qr_code = models.CharField(_('QR code token'), max_length=64, unique=True,
                               help_text=_('Unique token for QR code verification'))
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('point of interest')
        verbose_name_plural = _('points of interest')
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('accounts:poi_detail', kwargs={'pk': self.pk})

    @property
    def challenges_count(self):
        return self.challenges.filter(is_active=True).count()

    @property
    def active_challenges(self):
        return self.challenges.filter(is_active=True)


class Challenge(models.Model):
    """
    Challenge model linked to a POI.
    Based on SDD: poi, title, description, base_points, bonus_points, is_active
    """
    class VerificationMethod(models.TextChoices):
        GPS = 'gps', _('GPS')
        QR = 'qr', _('QR Code')

    poi = models.ForeignKey(
        POI,
        on_delete=models.CASCADE,
        related_name='challenges',
        verbose_name=_('point of interest')
    )
    title = models.CharField(_('title'), max_length=100)
    description = models.TextField(_('description'), max_length=500, blank=True)
    base_points = models.PositiveIntegerField(
        _('base points'),
        validators=[MinValueValidator(1)],
        help_text=_('Points awarded for completing this challenge')
    )
    bonus_points = models.PositiveIntegerField(
        _('bonus points'),
        default=0,
        help_text=_('Extra points if completed within 24 hours of joining')
    )
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('challenge')
        verbose_name_plural = _('challenges')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.poi.name})"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('accounts:challenge_detail', kwargs={'pk': self.pk})

    @property
    def total_points(self):
        return self.base_points + self.bonus_points


class UserChallenge(models.Model):
    """
    Junction model for user-challenge participation.
    Based on SDD: user, challenge, activity, status, joined_at, completed_at, verified_by, points_awarded
    """
    class Status(models.TextChoices):
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')

    class VerifiedBy(models.TextChoices):
        GPS = 'gps', _('GPS')
        QR = 'qr', _('QR Code')

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_challenges',
        verbose_name=_('user')
    )
    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name='user_challenges',
        verbose_name=_('challenge')
    )
    activity = models.OneToOneField(
        Activity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user_challenge',
        verbose_name=_('completion activity'),
        help_text=_('Activity used to complete this challenge (one activity per challenge)')
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=Status.choices,
        default=Status.IN_PROGRESS
    )
    joined_at = models.DateTimeField(_('joined at'), auto_now_add=True)
    completed_at = models.DateTimeField(_('completed at'), null=True, blank=True)
    verified_by = models.CharField(
        _('verified by'),
        max_length=10,
        choices=VerifiedBy.choices,
        null=True,
        blank=True
    )
    points_awarded = models.PositiveIntegerField(_('points awarded'), default=0)

    class Meta:
        verbose_name = _('user challenge')
        verbose_name_plural = _('user challenges')
        ordering = ['-joined_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'challenge'],
                name='unique_user_challenge'
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.challenge.title} ({self.get_status_display()})"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('accounts:user_challenge_detail', kwargs={'pk': self.pk})

    def can_complete_with_activity(self, activity):
        """Check if the given activity can complete this challenge."""
        if self.status != self.Status.IN_PROGRESS:
            return False
        if activity.user != self.user:
            return False
        if activity.end_time <= self.joined_at:
            return False
        # Check if activity is already used for another challenge
        if UserChallenge.objects.filter(activity=activity).exclude(pk=self.pk).exists():
            return False
        return True

    def complete_challenge(self, activity, verified_by):
        """Complete the challenge and award points."""
        from django.utils import timezone
        self.activity = activity
        self.status = self.Status.COMPLETED
        self.completed_at = timezone.now()
        self.verified_by = verified_by

        # Calculate points: base + bonus if within 24 hours
        time_diff = self.completed_at - self.joined_at
        if time_diff <= timedelta(hours=24):
            self.points_awarded = self.challenge.base_points + self.challenge.bonus_points
        else:
            self.points_awarded = self.challenge.base_points

        self.save()

        # Check and unlock achievements
        self.check_achievements()

        return self.points_awarded

    def check_achievements(self):
        """Check if any achievements should be unlocked."""
        # This will be called after saving, achievements are checked globally
        pass


class Achievement(models.Model):
    """
    Achievement model.
    Based on SDD: name, description, criteria_type, criteria_value
    """
    class CriteriaType(models.TextChoices):
        CHALLENGES_COMPLETED = 'challenges_completed', _('Challenges Completed')
        TOTAL_DISTANCE = 'total_distance', _('Total Distance (km)')
        TOTAL_POINTS = 'total_points', _('Total Points')

    name = models.CharField(_('name'), max_length=60)
    description = models.TextField(_('description'), max_length=255)
    criteria_type = models.CharField(
        _('criteria type'),
        max_length=30,
        choices=CriteriaType.choices
    )
    criteria_value = models.PositiveIntegerField(
        _('criteria value'),
        validators=[MinValueValidator(1)],
        help_text=_('Target value to unlock this achievement')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('achievement')
        verbose_name_plural = _('achievements')
        ordering = ['criteria_type', 'criteria_value']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('accounts:achievement_detail', kwargs={'pk': self.pk})


class UserAchievement(models.Model):
    """
    Junction model for user-achievement unlocks.
    Based on SDD: user, achievement, earned_at
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_achievements',
        verbose_name=_('user')
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.CASCADE,
        related_name='user_achievements',
        verbose_name=_('achievement')
    )
    earned_at = models.DateTimeField(_('earned at'), auto_now_add=True)

    class Meta:
        verbose_name = _('user achievement')
        verbose_name_plural = _('user achievements')
        ordering = ['-earned_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'achievement'],
                name='unique_user_achievement'
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('accounts:user_achievement_detail', kwargs={'pk': self.pk})