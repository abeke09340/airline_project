from django.urls import path
from . import views

urlpatterns = [
    # Основные страницы
    path('', views.index, name='index'),
    path('flight/<int:flight_id>/', views.flight_detail, name='flight_detail'),
    path('flight/<int:flight_id>/book/', views.booking_page, name='booking_page'),
    path('booking/confirm/', views.booking_confirm, name='booking_confirm'),
    path('manage/', views.manage_booking, name='manage_booking'),
    path('airport/<int:airport_id>/', views.airport_detail, name='airport_detail'),
    
    # Аутентификация
    path('register/', views.register, name='register'),
    
    # Профиль пользователя
    path('profile/', views.user_profile, name='user_profile'),
    
    # Админ-панель (новое название - dashboard)
    path('dashboard/users/', views.admin_users, name='admin_users'),
    path('dashboard/user/<int:user_id>/edit/', views.admin_user_edit, name='admin_user_edit'),
    path('dashboard/user/<int:user_id>/delete/', views.admin_user_delete, name='admin_user_delete'),
    path('dashboard/user/create/', views.admin_user_create, name='admin_user_create'),
    
    # API endpoints
    path('api/flights/', views.api_flights_list, name='api_flights_list'),
    path('api/flights/<int:flight_id>/', views.api_flight_detail, name='api_flight_detail'),
]

