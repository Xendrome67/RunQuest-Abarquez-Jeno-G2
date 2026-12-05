from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponseForbidden
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Avg
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, ActivityForm
from .models import User, Activity


def register_view(request):
    """
    Handle user registration.
    Validates input, checks for unique username/email, hashes password.
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Account created successfully for {user.username}! Please log in.')
            return redirect('accounts:login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """
    Handle user login.
    Authenticates with email or username.
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            # Try to authenticate with email first, then username
            user = authenticate(request, username=username, password=password)
            if user is None and '@' in username:
                # Try with email
                try:
                    user_obj = User.objects.get(email__iexact=username)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    pass

            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                # Redirect to role-based dashboard
                return redirect(user.get_dashboard_url())
            else:
                messages.error(request, 'Invalid email/username or password.')
        else:
            messages.error(request, 'Invalid email/username or password.')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Handle user logout."""
    username = request.user.username
    logout(request)
    messages.success(request, f'You have been logged out, {username}. See you soon!')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    """
    Display user profile.
    Users can only view their own profile.
    """
    user = request.user
    return render(request, 'accounts/profile.html', {'user': user})


@login_required
def profile_edit_view(request):
    """
    Handle user profile updates.
    Users can only edit their own profile.
    """
    user = request.user

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=user)

    return render(request, 'accounts/profile_edit.html', {'form': form, 'user': user})


@login_required
def dashboard_view(request):
    """
    Redirect to the appropriate role-based dashboard.
    """
    return redirect(request.user.get_dashboard_url())


@login_required
def admin_dashboard_view(request):
    """
    Admin dashboard - only accessible by admin users.
    """
    if not request.user.is_admin():
        messages.error(request, 'You do not have permission to access the admin dashboard.')
        return redirect('accounts:customer_dashboard')

    # Get statistics for admin dashboard
    total_users = User.objects.count()
    admin_users = User.objects.filter(role=User.Role.ADMIN).count()
    customer_users = User.objects.filter(role=User.Role.CUSTOMER).count()
    recent_users = User.objects.order_by('-created_at')[:5]

    context = {
        'total_users': total_users,
        'admin_users': admin_users,
        'customer_users': customer_users,
        'recent_users': recent_users,
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
def customer_dashboard_view(request):
    """
    Customer dashboard - only accessible by customer users.
    """
    if not request.user.is_customer():
        messages.error(request, 'You do not have permission to access the customer dashboard.')
        return redirect('accounts:admin_dashboard')

    # Get customer-specific data including activity stats
    user = request.user
    activities = Activity.objects.filter(user=user)

    # Activity statistics
    total_activities = activities.count()
    total_distance_m = activities.aggregate(Sum('distance_m'))['distance_m__sum'] or 0
    total_duration_sec = activities.aggregate(Sum('duration_sec'))['duration_sec__sum'] or 0

    # Recent activities (last 5)
    recent_activities = activities[:5]

    # Activity type breakdown
    walk_activities = activities.filter(activity_type=Activity.ActivityType.WALK)
    jog_activities = activities.filter(activity_type=Activity.ActivityType.JOG)
    walk_count = walk_activities.count()
    jog_count = jog_activities.count()
    walk_distance_m = walk_activities.aggregate(Sum('distance_m'))['distance_m__sum'] or 0
    jog_distance_m = jog_activities.aggregate(Sum('distance_m'))['distance_m__sum'] or 0
    walk_duration_sec = walk_activities.aggregate(Sum('duration_sec'))['duration_sec__sum'] or 0
    jog_duration_sec = jog_activities.aggregate(Sum('duration_sec'))['duration_sec__sum'] or 0

    # Weekly stats (last 7 days)
    from django.utils import timezone
    from datetime import timedelta
    week_ago = timezone.now() - timedelta(days=7)
    weekly_activities = activities.filter(start_time__gte=week_ago)
    weekly_count = weekly_activities.count()
    weekly_distance_m = weekly_activities.aggregate(Sum('distance_m'))['distance_m__sum'] or 0
    weekly_duration_sec = weekly_activities.aggregate(Sum('duration_sec'))['duration_sec__sum'] or 0

    # Monthly stats (last 30 days)
    month_ago = timezone.now() - timedelta(days=30)
    monthly_activities = activities.filter(start_time__gte=month_ago)
    monthly_count = monthly_activities.count()
    monthly_distance_m = monthly_activities.aggregate(Sum('distance_m'))['distance_m__sum'] or 0
    monthly_duration_sec = monthly_activities.aggregate(Sum('duration_sec'))['duration_sec__sum'] or 0

    # Average pace (if any activities)
    avg_pace = None
    if total_distance_m > 0 and total_duration_sec > 0:
        avg_pace = round((total_duration_sec / 60) / (float(total_distance_m) / 1000), 2)

    context = {
        'user': user,
        'total_activities': total_activities,
        'total_distance_km': round(total_distance_m / 1000, 2),
        'total_duration_min': round(total_duration_sec / 60, 1),
        'avg_pace': avg_pace,
        'recent_activities': recent_activities,
        'walk_count': walk_count,
        'jog_count': jog_count,
        'walk_distance_km': round(walk_distance_m / 1000, 2),
        'jog_distance_km': round(jog_distance_m / 1000, 2),
        'walk_duration_min': round(walk_duration_sec / 60, 1),
        'jog_duration_min': round(jog_duration_sec / 60, 1),
        'weekly_count': weekly_count,
        'weekly_distance_km': round(weekly_distance_m / 1000, 2),
        'weekly_duration_min': round(weekly_duration_sec / 60, 1),
        'monthly_count': monthly_count,
        'monthly_distance_km': round(monthly_distance_m / 1000, 2),
        'monthly_duration_min': round(monthly_duration_sec / 60, 1),
    }
    return render(request, 'accounts/customer_dashboard.html', context)


# =============================================================================
# Activity Views (F-04: Activity Recording)
# =============================================================================

@login_required
def activity_list_view(request):
    """
    Display paginated list of user's activities.
    Only shows activities belonging to the authenticated user.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    activities = Activity.objects.filter(user=request.user)

    # Pagination
    paginator = Paginator(activities, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Summary stats for the list view
    total_activities = activities.count()
    total_distance_m = activities.aggregate(Sum('distance_m'))['distance_m__sum'] or 0
    total_duration_sec = activities.aggregate(Sum('duration_sec'))['duration_sec__sum'] or 0

    context = {
        'page_obj': page_obj,
        'total_activities': total_activities,
        'total_distance_km': round(total_distance_m / 1000, 2),
        'total_duration_min': round(total_duration_sec / 60, 1),
    }
    return render(request, 'accounts/activity_list.html', context)


@login_required
def activity_create_view(request):
    """
    Create a new activity (walk or jog).
    Only accessible to customer (player) users.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    if request.method == 'POST':
        form = ActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.user = request.user
            activity.save()
            messages.success(request, f'Activity recorded successfully! {activity.get_activity_type_display()} - {activity.distance_km} km in {activity.duration_minutes} min.')
            return redirect('accounts:activity_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        # Pre-fill with current time for convenience
        from django.utils import timezone
        now = timezone.now()
        initial = {
            'start_time': now.replace(second=0, microsecond=0),
            'end_time': now.replace(second=0, microsecond=0),
        }
        form = ActivityForm(initial=initial)

    context = {
        'form': form,
        'title': 'Record New Activity',
        'submit_text': 'Save Activity',
    }
    return render(request, 'accounts/activity_form.html', context)


@login_required
def activity_detail_view(request, pk):
    """
    Display details of a specific activity.
    Users can only view their own activities.
    """
    activity = get_object_or_404(Activity, pk=pk, user=request.user)

    context = {
        'activity': activity,
    }
    return render(request, 'accounts/activity_detail.html', context)


@login_required
def activity_edit_view(request, pk):
    """
    Edit an existing activity.
    Users can only edit their own activities.
    """
    activity = get_object_or_404(Activity, pk=pk, user=request.user)

    if request.method == 'POST':
        form = ActivityForm(request.POST, instance=activity)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity updated successfully!')
            return redirect('accounts:activity_detail', pk=activity.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ActivityForm(instance=activity)

    context = {
        'form': form,
        'activity': activity,
        'title': 'Edit Activity',
        'submit_text': 'Update Activity',
    }
    return render(request, 'accounts/activity_form.html', context)


@login_required
def activity_delete_view(request, pk):
    """
    Delete an activity.
    Users can only delete their own activities.
    Requires confirmation via POST.
    """
    activity = get_object_or_404(Activity, pk=pk, user=request.user)

    if request.method == 'POST':
        activity_type = activity.get_activity_type_display()
        activity.delete()
        messages.success(request, f'{activity_type} activity deleted successfully.')
        return redirect('accounts:activity_list')

    context = {
        'activity': activity,
    }
    return render(request, 'accounts/activity_confirm_delete.html', context)