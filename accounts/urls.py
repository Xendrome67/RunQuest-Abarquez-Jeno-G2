from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Profile
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),

    # Dashboards
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('dashboard/admin/', views.admin_dashboard_view, name='admin_dashboard'),
    path('dashboard/customer/', views.customer_dashboard_view, name='customer_dashboard'),

    # Activities (F-04: Activity Recording)
    path('activities/', views.activity_list_view, name='activity_list'),
    path('activities/new/', views.activity_create_view, name='activity_create'),
    path('activities/<int:pk>/', views.activity_detail_view, name='activity_detail'),
    path('activities/<int:pk>/edit/', views.activity_edit_view, name='activity_edit'),
    path('activities/<int:pk>/delete/', views.activity_delete_view, name='activity_delete'),

    # POIs (F-05: Points of Interest)
    path('pois/', views.poi_list_view, name='poi_list'),
    path('pois/<int:pk>/', views.poi_detail_view, name='poi_detail'),

    # Challenges (F-06: Challenges)
    path('challenges/', views.challenge_list_view, name='challenge_list'),
    path('challenges/<int:pk>/', views.challenge_detail_view, name='challenge_detail'),
    path('challenges/<int:pk>/join/', views.join_challenge_view, name='join_challenge'),
    path('challenges/<int:pk>/verify/', views.verify_challenge_view, name='verify_challenge'),
    path('my-challenges/', views.my_challenges_view, name='my_challenges'),

    # Achievements (F-07: Points and Achievements)
    path('achievements/', views.achievement_list_view, name='achievement_list'),

    # Admin Content Management (F-08: Content Administration)
    path('admin/pois/', views.admin_poi_list_view, name='admin_poi_list'),
    path('admin/pois/new/', views.admin_poi_create_view, name='admin_poi_create'),
    path('admin/pois/<int:pk>/edit/', views.admin_poi_edit_view, name='admin_poi_edit'),
    path('admin/pois/<int:pk>/delete/', views.admin_poi_delete_view, name='admin_poi_delete'),
    path('admin/challenges/', views.admin_challenge_list_view, name='admin_challenge_list'),
    path('admin/challenges/new/', views.admin_challenge_create_view, name='admin_challenge_create'),
    path('admin/challenges/<int:pk>/edit/', views.admin_challenge_edit_view, name='admin_challenge_edit'),
    path('admin/challenges/<int:pk>/delete/', views.admin_challenge_delete_view, name='admin_challenge_delete'),
    path('admin/achievements/', views.admin_achievement_list_view, name='admin_achievement_list'),
    path('admin/achievements/new/', views.admin_achievement_create_view, name='admin_achievement_create'),
    path('admin/achievements/<int:pk>/edit/', views.admin_achievement_edit_view, name='admin_achievement_edit'),
    path('admin/achievements/<int:pk>/delete/', views.admin_achievement_delete_view, name='admin_achievement_delete'),
]