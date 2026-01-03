from django.urls import path
from user import views

urlpatterns = [
    path('register_user/', views.register_user, name='register_user'),
    path('user_profile/', views.user_profile, name='user_profile'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('user_profile/<int:user_id>/', views.view_user_profile, name='view_user_profile'),
]




