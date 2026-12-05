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
]