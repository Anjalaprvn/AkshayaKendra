from django.urls import path
from temp import views

urlpatterns = [
    path('mainpage/', views.mainpage, name='mainpage'),
    path('admin_home/', views.admin_home, name='admin_home'),
    path('staff_home/', views.staff_home, name='staff_home'),
    path('user_home/', views.user_home, name='user_home'),
    path('my_profile/', views.my_profile, name='my_profile'),
    path('rejected_applications/', views.view_rejected_applications, name='rejected_applications'),
    path('view_all_users/', views.view_all_users, name='view_all_users'),
    path('clear_all_users/', views.clear_all_users, name='clear_all_users'),
]