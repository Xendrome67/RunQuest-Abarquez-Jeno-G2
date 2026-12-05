from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Activity, POI, Challenge, UserChallenge, Achievement


class UserRegistrationForm(UserCreationForm):
    """Form for user registration with email, username, password confirmation, and role selection."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
        })
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Choose a username',
        })
    )
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password',
        }),
        help_text="Your password must contain at least 8 characters."
    )
    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password',
        }),
        help_text="Enter the same password as before, for verification."
    )
    role = forms.ChoiceField(
        choices=User.Role.choices,
        initial=User.Role.CUSTOMER,
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
        help_text="Select your role. Admins have access to the admin dashboard."
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Phone number (optional)',
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'phone', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']
        user.phone = self.cleaned_data['phone']
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """Form for user login."""

    username = forms.CharField(
        label="Email or Username",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email or username',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Allow login with email or username
        self.fields['username'].label = "Email or Username"


class UserProfileForm(forms.ModelForm):
    """Form for updating user profile."""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone', 'profile_photo')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First name',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email address',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone number',
            }),
            'profile_photo': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email


class ActivityForm(forms.ModelForm):
    """Form for creating and editing activities (walks/jogs)."""

    activity_type = forms.ChoiceField(
        choices=Activity.ActivityType.choices,
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
        help_text="Select whether this was a walk or a jog."
    )
    start_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={
            'class': 'form-control',
            'type': 'datetime-local',
        }),
        help_text="When did the activity start?"
    )
    end_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={
            'class': 'form-control',
            'type': 'datetime-local',
        }),
        help_text="When did the activity end?"
    )
    duration_sec = forms.IntegerField(
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Duration in seconds (e.g., 1800 for 30 minutes)',
            'min': '0',
        }),
        help_text="Total duration in seconds."
    )
    distance_m = forms.DecimalField(
        max_digits=9,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Distance in meters (e.g., 5000 for 5 km)',
            'min': '0',
            'step': '0.01',
        }),
        help_text="Total distance in meters."
    )

    class Meta:
        model = Activity
        fields = ('activity_type', 'start_time', 'end_time', 'duration_sec', 'distance_m')

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        duration_sec = cleaned_data.get('duration_sec')
        distance_m = cleaned_data.get('distance_m')

        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError("End time must be after start time.")

        if duration_sec is not None and duration_sec < 0:
            raise forms.ValidationError("Duration cannot be negative.")

        if distance_m is not None and distance_m < 0:
            raise forms.ValidationError("Distance cannot be negative.")

        # Validate duration matches time difference (within reasonable tolerance)
        if start_time and end_time and duration_sec is not None:
            expected_duration = int((end_time - start_time).total_seconds())
            # Allow 10% tolerance for manual entry
            if abs(duration_sec - expected_duration) > max(60, expected_duration * 0.1):
                raise forms.ValidationError(
                    f"Duration ({duration_sec}s) doesn't match the time difference "
                    f"({expected_duration}s). Please check your entries."
                )

        return cleaned_data

    def save(self, commit=True, user=None):
        activity = super().save(commit=False)
        if user:
            activity.user = user
        if commit:
            activity.save()
        return activity


class POIForm(forms.ModelForm):
    """Form for creating and editing POIs (Admin only)."""

    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'POI name (e.g., Central Park, City Hall)',
        }),
        help_text="Unique name for the point of interest."
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Brief description of this location...',
        }),
        help_text="Optional description of the POI."
    )
    latitude = forms.DecimalField(
        max_digits=9,
        decimal_places=6,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Latitude (e.g., 14.5995)',
            'step': '0.000001',
        }),
        help_text="Latitude coordinate of the POI."
    )
    longitude = forms.DecimalField(
        max_digits=9,
        decimal_places=6,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Longitude (e.g., 120.9842)',
            'step': '0.000001',
        }),
        help_text="Longitude coordinate of the POI."
    )
    radius_m = forms.IntegerField(
        min_value=10,
        max_value=500,
        initial=50,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '50',
            'min': '10',
            'max': '500',
        }),
        help_text="GPS verification radius in meters (10-500)."
    )
    qr_code = forms.CharField(
        max_length=64,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Auto-generated or custom QR token',
        }),
        help_text="Unique token for QR code verification. Leave blank to auto-generate."
    )
    is_active = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        help_text="Uncheck to deactivate this POI (hidden from players)."
    )

    class Meta:
        model = POI
        fields = ('name', 'description', 'latitude', 'longitude', 'radius_m', 'qr_code', 'is_active')

    def clean_qr_code(self):
        qr_code = self.cleaned_data.get('qr_code')
        if not qr_code:
            # Auto-generate a unique QR code
            import uuid
            qr_code = uuid.uuid4().hex[:32]
        elif POI.objects.filter(qr_code=qr_code).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This QR code token is already in use.")
        return qr_code


class ChallengeForm(forms.ModelForm):
    """Form for creating and editing Challenges (Admin only)."""

    poi = forms.ModelChoiceField(
        queryset=POI.objects.filter(is_active=True),
        widget=forms.Select(attrs={
            'class': 'form-select',
        }),
        help_text="Select the POI for this challenge."
    )
    title = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Challenge title (e.g., "Run to City Hall")',
        }),
        help_text="Name of the challenge."
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Instructions for completing this challenge...',
        }),
        help_text="Optional instructions for players."
    )
    base_points = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '100',
            'min': '1',
        }),
        help_text="Base points awarded for completing this challenge."
    )
    bonus_points = forms.IntegerField(
        min_value=0,
        initial=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '50',
            'min': '0',
        }),
        help_text="Bonus points if completed within 24 hours of joining."
    )
    is_active = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        help_text="Uncheck to deactivate this challenge (hidden from players)."
    )

    class Meta:
        model = Challenge
        fields = ('poi', 'title', 'description', 'base_points', 'bonus_points', 'is_active')


class JoinChallengeForm(forms.Form):
    """Form for a player to join a challenge."""

    def __init__(self, *args, user=None, challenge=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.challenge = challenge

    def clean(self):
        cleaned_data = super().clean()
        if self.user and self.challenge:
            # Check if user already joined
            if UserChallenge.objects.filter(user=self.user, challenge=self.challenge).exists():
                raise forms.ValidationError("You have already joined this challenge.")

            # Check max 3 challenges in progress
            in_progress_count = UserChallenge.objects.filter(
                user=self.user,
                status=UserChallenge.Status.IN_PROGRESS
            ).count()
            if in_progress_count >= 3:
                raise forms.ValidationError("You can have at most 3 challenges in progress at the same time.")

            # Check challenge is active
            if not self.challenge.is_active:
                raise forms.ValidationError("This challenge is no longer available.")

            # Check POI is active
            if not self.challenge.poi.is_active:
                raise forms.ValidationError("The POI for this challenge is inactive.")
        return cleaned_data


class VerifyChallengeForm(forms.Form):
    """Form for verifying challenge completion via GPS or QR code."""

    VERIFICATION_CHOICES = [
        ('gps', 'GPS Verification'),
        ('qr', 'QR Code Verification'),
    ]

    verification_method = forms.ChoiceField(
        choices=VERIFICATION_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
        }),
        initial='gps',
    )
    qr_code = forms.CharField(
        required=False,
        max_length=64,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Scan or enter QR code from POI',
        }),
        help_text="Enter the QR code displayed at the POI location."
    )
    activity_id = forms.IntegerField(
        required=False,
        widget=forms.HiddenInput(),
        help_text="ID of the activity used to complete this challenge."
    )

    def __init__(self, *args, user=None, user_challenge=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.user_challenge = user_challenge

    def clean(self):
        cleaned_data = super().clean()
        method = cleaned_data.get('verification_method')
        qr_code = cleaned_data.get('qr_code')
        activity_id = cleaned_data.get('activity_id')

        if method == 'qr' and not qr_code:
            raise forms.ValidationError("QR code is required for QR verification.")

        if activity_id:
            try:
                activity = Activity.objects.get(pk=activity_id)
                if activity.user != self.user:
                    raise forms.ValidationError("You can only use your own activities.")
            except Activity.DoesNotExist:
                raise forms.ValidationError("Selected activity does not exist.")

            # Check if activity can complete this challenge
            if not self.user_challenge.can_complete_with_activity(activity):
                raise forms.ValidationError(
                    "This activity cannot be used to complete the challenge. "
                    "It must have ended after you joined the challenge and not be used for another challenge."
                )
        else:
            raise forms.ValidationError("Please select an activity to complete this challenge.")

        # Verify QR code if using QR method
        if method == 'qr' and qr_code:
            if qr_code != self.user_challenge.challenge.poi.qr_code:
                raise forms.ValidationError("Invalid QR code. Please scan the code at the POI location.")

        return cleaned_data


class AchievementForm(forms.ModelForm):
    """Form for creating and editing Achievements (Admin only)."""

    class Meta:
        model = Achievement
        fields = ('name', 'description', 'criteria_type', 'criteria_value')
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Achievement name (e.g., "Marathon Runner")',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'How to unlock this achievement...',
            }),
            'criteria_type': forms.Select(attrs={
                'class': 'form-select',
            }),
            'criteria_value': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Target value (e.g., 42 for 42km total distance)',
                'min': '1',
            }),
        }
        help_texts = {
            'name': 'Unique name for the achievement.',
            'description': 'Description of how to earn this achievement.',
            'criteria_type': 'What metric to measure for this achievement.',
            'criteria_value': 'Target value to unlock the achievement.',
        }