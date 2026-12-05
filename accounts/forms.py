from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Activity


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