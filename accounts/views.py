from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponseForbidden, JsonResponse
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from .forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm, ActivityForm,
    POIForm, ChallengeForm, JoinChallengeForm, VerifyChallengeForm, AchievementForm
)
from .models import User, Activity, POI, Challenge, UserChallenge, Achievement, UserAchievement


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

    # Content statistics
    total_pois = POI.objects.count()
    active_pois = POI.objects.filter(is_active=True).count()
    total_challenges = Challenge.objects.count()
    active_challenges = Challenge.objects.filter(is_active=True).count()
    total_achievements = Achievement.objects.count()

    # Recent content
    recent_pois = POI.objects.order_by('-created_at')[:3]
    recent_challenges = Challenge.objects.select_related('poi').order_by('-created_at')[:3]

    context = {
        'total_users': total_users,
        'admin_users': admin_users,
        'customer_users': customer_users,
        'recent_users': recent_users,
        'total_pois': total_pois,
        'active_pois': active_pois,
        'total_challenges': total_challenges,
        'active_challenges': active_challenges,
        'total_achievements': total_achievements,
        'recent_pois': recent_pois,
        'recent_challenges': recent_challenges,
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

    # Challenges & Points data
    user_challenges = UserChallenge.objects.filter(user=user).select_related('challenge', 'challenge__poi')
    in_progress_challenges = user_challenges.filter(status=UserChallenge.Status.IN_PROGRESS)
    completed_challenges = user_challenges.filter(status=UserChallenge.Status.COMPLETED)
    total_points = completed_challenges.aggregate(Sum('points_awarded'))['points_awarded__sum'] or 0

    # Recent completed challenges
    recent_completed = completed_challenges.order_by('-completed_at')[:3]

    # Achievements
    earned_achievements = UserAchievement.objects.filter(user=user).select_related('achievement').order_by('-earned_at')[:3]
    total_achievements = Achievement.objects.count()
    earned_count = UserAchievement.objects.filter(user=user).count()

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
        # Gamification data
        'total_points': total_points,
        'in_progress_challenges': in_progress_challenges,
        'completed_challenges_count': completed_challenges.count(),
        'recent_completed_challenges': recent_completed,
        'earned_achievements': earned_achievements,
        'earned_achievements_count': earned_count,
        'total_achievements': total_achievements,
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


# =============================================================================
# POI Views (F-05: Points of Interest)
# =============================================================================

@login_required
def poi_list_view(request):
    """
    Display list of active POIs for players.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    pois = POI.objects.filter(is_active=True).prefetch_related('challenges')

    context = {
        'pois': pois,
    }
    return render(request, 'accounts/poi_list.html', context)


@login_required
def poi_detail_view(request, pk):
    """
    Display details of a specific POI with its challenges.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    poi = get_object_or_404(POI, pk=pk, is_active=True)
    challenges = poi.challenges.filter(is_active=True)

    # Check which challenges the user has joined
    user_challenges = UserChallenge.objects.filter(
        user=request.user,
        challenge__in=challenges
    ).select_related('challenge')
    joined_challenge_ids = {uc.challenge_id for uc in user_challenges}

    context = {
        'poi': poi,
        'challenges': challenges,
        'joined_challenge_ids': joined_challenge_ids,
    }
    return render(request, 'accounts/poi_detail.html', context)


# =============================================================================
# Challenge Views (F-06: Challenges)
# =============================================================================

@login_required
def challenge_list_view(request):
    """
    Display list of active challenges for players.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    challenges = Challenge.objects.filter(is_active=True, poi__is_active=True).select_related('poi')

    # Check which challenges the user has joined
    user_challenges = UserChallenge.objects.filter(
        user=request.user,
        challenge__in=challenges
    ).select_related('challenge')
    joined_challenge_ids = {uc.challenge_id for uc in user_challenges}

    context = {
        'challenges': challenges,
        'joined_challenge_ids': joined_challenge_ids,
    }
    return render(request, 'accounts/challenge_list.html', context)


@login_required
def challenge_detail_view(request, pk):
    """
    Display details of a specific challenge.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    challenge = get_object_or_404(Challenge, pk=pk, is_active=True, poi__is_active=True)

    # Check if user has joined
    user_challenge = UserChallenge.objects.filter(
        user=request.user,
        challenge=challenge
    ).first()

    # Get user's activities that could complete this challenge
    available_activities = Activity.objects.filter(
        user=request.user,
        end_time__gte=timezone.now() - timedelta(days=30)  # Recent activities
    ).order_by('-end_time') if user_challenge and user_challenge.status == UserChallenge.Status.IN_PROGRESS else Activity.objects.none()

    context = {
        'challenge': challenge,
        'user_challenge': user_challenge,
        'available_activities': available_activities,
    }
    return render(request, 'accounts/challenge_detail.html', context)


@login_required
def join_challenge_view(request, pk):
    """
    Allow a player to join a challenge.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    challenge = get_object_or_404(Challenge, pk=pk, is_active=True, poi__is_active=True)

    if request.method == 'POST':
        form = JoinChallengeForm(request.POST, user=request.user, challenge=challenge)
        if form.is_valid():
            user_challenge = UserChallenge.objects.create(
                user=request.user,
                challenge=challenge,
                status=UserChallenge.Status.IN_PROGRESS,
                joined_at=timezone.now(),
            )
            messages.success(request, f'You have joined "{challenge.title}"! Complete it by reaching the POI and verifying via GPS or QR code.')
            return redirect('accounts:challenge_detail', pk=challenge.pk)
        else:
            for error in form.non_field_errors():
                messages.error(request, error)
    else:
        form = JoinChallengeForm(user=request.user, challenge=challenge)

    return redirect('accounts:challenge_detail', pk=challenge.pk)


@login_required
def verify_challenge_view(request, pk):
    """
    Verify challenge completion via GPS or QR code.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    user_challenge = get_object_or_404(UserChallenge, pk=pk, user=request.user)

    if user_challenge.status != UserChallenge.Status.IN_PROGRESS:
        messages.error(request, 'This challenge is not in progress.')
        return redirect('accounts:challenge_detail', pk=user_challenge.challenge.pk)

    if request.method == 'POST':
        form = VerifyChallengeForm(request.POST, user=request.user, user_challenge=user_challenge)
        if form.is_valid():
            method = form.cleaned_data['verification_method']
            activity_id = form.cleaned_data['activity_id']
            activity = Activity.objects.get(pk=activity_id)

            # Complete the challenge
            points = user_challenge.complete_challenge(activity, method)

            # Check achievements
            check_and_unlock_achievements(request.user)

            messages.success(request, f'Challenge completed! You earned {points} points!')
            return redirect('accounts:my_challenges')
        else:
            for error in form.non_field_errors():
                messages.error(request, error)
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = VerifyChallengeForm(user=request.user, user_challenge=user_challenge)

    # Get user's activities that can complete this challenge
    available_activities = Activity.objects.filter(
        user=request.user,
        end_time__gte=user_challenge.joined_at
    ).exclude(
        user_challenge__isnull=False  # Exclude activities already used for other challenges
    ).order_by('-end_time')

    context = {
        'form': form,
        'user_challenge': user_challenge,
        'available_activities': available_activities,
    }
    return render(request, 'accounts/verify_challenge.html', context)


@login_required
def my_challenges_view(request):
    """
    Display player's joined challenges with status.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    user_challenges = UserChallenge.objects.filter(user=request.user).select_related('challenge', 'challenge__poi', 'activity').order_by('-joined_at')

    # Separate by status
    in_progress = user_challenges.filter(status=UserChallenge.Status.IN_PROGRESS)
    completed = user_challenges.filter(status=UserChallenge.Status.COMPLETED)

    # Total points earned
    total_points = completed.aggregate(Sum('points_awarded'))['points_awarded__sum'] or 0

    context = {
        'in_progress_challenges': in_progress,
        'completed_challenges': completed,
        'total_points': total_points,
    }
    return render(request, 'accounts/my_challenges.html', context)


# =============================================================================
# Achievement Views (F-07: Points and Achievements)
# =============================================================================

@login_required
def achievement_list_view(request):
    """
    Display all achievements with player's progress.
    """
    if not request.user.is_customer():
        messages.error(request, 'This feature is only available for players.')
        return redirect('accounts:admin_dashboard')

    achievements = Achievement.objects.all().order_by('criteria_type', 'criteria_value')

    # Get user's earned achievements
    earned_achievement_ids = set(
        UserAchievement.objects.filter(user=request.user).values_list('achievement_id', flat=True)
    )

    # Calculate progress for each achievement
    user_total_distance_km = Activity.objects.filter(user=request.user).aggregate(
        Sum('distance_m')
    )['distance_m__sum'] or 0
    user_total_distance_km = round(float(user_total_distance_km) / 1000, 2)

    user_total_points = UserChallenge.objects.filter(
        user=request.user,
        status=UserChallenge.Status.COMPLETED
    ).aggregate(Sum('points_awarded'))['points_awarded__sum'] or 0

    user_completed_challenges = UserChallenge.objects.filter(
        user=request.user,
        status=UserChallenge.Status.COMPLETED
    ).count()

    achievement_data = []
    for achievement in achievements:
        earned = achievement.id in earned_achievement_ids
        progress = 0
        target = achievement.criteria_value

        if achievement.criteria_type == Achievement.CriteriaType.TOTAL_DISTANCE:
            progress = min(100, round((user_total_distance_km / target) * 100)) if target > 0 else 0
            current_value = user_total_distance_km
        elif achievement.criteria_type == Achievement.CriteriaType.TOTAL_POINTS:
            progress = min(100, round((user_total_points / target) * 100)) if target > 0 else 0
            current_value = user_total_points
        elif achievement.criteria_type == Achievement.CriteriaType.CHALLENGES_COMPLETED:
            progress = min(100, round((user_completed_challenges / target) * 100)) if target > 0 else 0
            current_value = user_completed_challenges

        achievement_data.append({
            'achievement': achievement,
            'earned': earned,
            'progress': progress,
            'current_value': current_value,
            'target_value': target,
        })

    context = {
        'achievement_data': achievement_data,
        'total_points': user_total_points,
        'total_distance_km': user_total_distance_km,
        'completed_challenges': user_completed_challenges,
    }
    return render(request, 'accounts/achievement_list.html', context)


def check_and_unlock_achievements(user):
    """
    Check and unlock achievements for a user based on their current stats.
    """
    # Get user's current stats
    user_total_distance_m = Activity.objects.filter(user=user).aggregate(
        Sum('distance_m')
    )['distance_m__sum'] or 0
    user_total_distance_km = round(float(user_total_distance_m) / 1000, 2)

    user_total_points = UserChallenge.objects.filter(
        user=user,
        status=UserChallenge.Status.COMPLETED
    ).aggregate(Sum('points_awarded'))['points_awarded__sum'] or 0

    user_completed_challenges = UserChallenge.objects.filter(
        user=user,
        status=UserChallenge.Status.COMPLETED
    ).count()

    # Check each unearned achievement
    earned_achievement_ids = set(
        UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True)
    )

    for achievement in Achievement.objects.exclude(id__in=earned_achievement_ids):
        unlocked = False

        if achievement.criteria_type == Achievement.CriteriaType.TOTAL_DISTANCE:
            if user_total_distance_km >= achievement.criteria_value:
                unlocked = True
        elif achievement.criteria_type == Achievement.CriteriaType.TOTAL_POINTS:
            if user_total_points >= achievement.criteria_value:
                unlocked = True
        elif achievement.criteria_type == Achievement.CriteriaType.CHALLENGES_COMPLETED:
            if user_completed_challenges >= achievement.criteria_value:
                unlocked = True

        if unlocked:
            UserAchievement.objects.create(
                user=user,
                achievement=achievement,
                earned_at=timezone.now()
            )


# =============================================================================
# Admin Content Management Views (F-08: Content Administration)
# =============================================================================

def admin_required(view_func):
    """Decorator to require admin role."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin():
            messages.error(request, 'Admin access required.')
            return redirect('accounts:customer_dashboard')
        return view_func(request, *args, **kwargs)
    return login_required(wrapper)


@admin_required
def admin_poi_list_view(request):
    """Admin view to list all POIs."""
    pois = POI.objects.all().prefetch_related('challenges').order_by('-created_at')
    return render(request, 'accounts/admin/poi_list.html', {'pois': pois})


@admin_required
def admin_poi_create_view(request):
    """Admin view to create a new POI."""
    if request.method == 'POST':
        form = POIForm(request.POST)
        if form.is_valid():
            poi = form.save()
            messages.success(request, f'POI "{poi.name}" created successfully!')
            return redirect('accounts:admin_poi_list')
    else:
        form = POIForm()
    return render(request, 'accounts/admin/poi_form.html', {'form': form, 'title': 'Create POI'})


@admin_required
def admin_poi_edit_view(request, pk):
    """Admin view to edit a POI."""
    poi = get_object_or_404(POI, pk=pk)
    if request.method == 'POST':
        form = POIForm(request.POST, instance=poi)
        if form.is_valid():
            form.save()
            messages.success(request, f'POI "{poi.name}" updated successfully!')
            return redirect('accounts:admin_poi_list')
    else:
        form = POIForm(instance=poi)
    return render(request, 'accounts/admin/poi_form.html', {'form': form, 'poi': poi, 'title': 'Edit POI'})


@admin_required
def admin_poi_delete_view(request, pk):
    """Admin view to deactivate a POI (soft delete)."""
    poi = get_object_or_404(POI, pk=pk)
    if request.method == 'POST':
        poi.is_active = False
        poi.save()
        messages.success(request, f'POI "{poi.name}" deactivated.')
        return redirect('accounts:admin_poi_list')
    return render(request, 'accounts/admin/poi_confirm_delete.html', {'poi': poi})


@admin_required
def admin_challenge_list_view(request):
    """Admin view to list all challenges."""
    challenges = Challenge.objects.select_related('poi').order_by('-created_at')
    return render(request, 'accounts/admin/challenge_list.html', {'challenges': challenges})


@admin_required
def admin_challenge_create_view(request):
    """Admin view to create a new challenge."""
    if request.method == 'POST':
        form = ChallengeForm(request.POST)
        if form.is_valid():
            challenge = form.save()
            messages.success(request, f'Challenge "{challenge.title}" created successfully!')
            return redirect('accounts:admin_challenge_list')
    else:
        form = ChallengeForm()
    return render(request, 'accounts/admin/challenge_form.html', {'form': form, 'title': 'Create Challenge'})


@admin_required
def admin_challenge_edit_view(request, pk):
    """Admin view to edit a challenge."""
    challenge = get_object_or_404(Challenge, pk=pk)
    if request.method == 'POST':
        form = ChallengeForm(request.POST, instance=challenge)
        if form.is_valid():
            form.save()
            messages.success(request, f'Challenge "{challenge.title}" updated successfully!')
            return redirect('accounts:admin_challenge_list')
    else:
        form = ChallengeForm(instance=challenge)
    return render(request, 'accounts/admin/challenge_form.html', {'form': form, 'challenge': challenge, 'title': 'Edit Challenge'})


@admin_required
def admin_challenge_delete_view(request, pk):
    """Admin view to deactivate a challenge (soft delete)."""
    challenge = get_object_or_404(Challenge, pk=pk)
    if request.method == 'POST':
        challenge.is_active = False
        challenge.save()
        messages.success(request, f'Challenge "{challenge.title}" deactivated.')
        return redirect('accounts:admin_challenge_list')
    return render(request, 'accounts/admin/challenge_confirm_delete.html', {'challenge': challenge})


@admin_required
def admin_achievement_list_view(request):
    """Admin view to list all achievements."""
    achievements = Achievement.objects.all().order_by('criteria_type', 'criteria_value')
    return render(request, 'accounts/admin/achievement_list.html', {'achievements': achievements})


@admin_required
def admin_achievement_create_view(request):
    """Admin view to create a new achievement."""
    if request.method == 'POST':
        form = AchievementForm(request.POST)
        if form.is_valid():
            achievement = form.save()
            messages.success(request, f'Achievement "{achievement.name}" created successfully!')
            return redirect('accounts:admin_achievement_list')
    else:
        form = AchievementForm()
    return render(request, 'accounts/admin/achievement_form.html', {'form': form, 'title': 'Create Achievement'})


@admin_required
def admin_achievement_edit_view(request, pk):
    """Admin view to edit an achievement."""
    achievement = get_object_or_404(Achievement, pk=pk)
    if request.method == 'POST':
        form = AchievementForm(request.POST, instance=achievement)
        if form.is_valid():
            form.save()
            messages.success(request, f'Achievement "{achievement.name}" updated successfully!')
            return redirect('accounts:admin_achievement_list')
    else:
        form = AchievementForm(instance=achievement)
    return render(request, 'accounts/admin/achievement_form.html', {'form': form, 'achievement': achievement, 'title': 'Edit Achievement'})


@admin_required
def admin_achievement_delete_view(request, pk):
    """Admin view to delete an achievement."""
    achievement = get_object_or_404(Achievement, pk=pk)
    if request.method == 'POST':
        achievement.delete()
        messages.success(request, f'Achievement "{achievement.name}" deleted.')
        return redirect('accounts:admin_achievement_list')
    return render(request, 'accounts/admin/achievement_confirm_delete.html', {'achievement': achievement})