from django.urls import path
from staff import views

urlpatterns = [
    path('register_staff/', views.register_staff, name='register_staff'),
    path('view_staff/', views.view_staff, name='view_staff'),
    path('view_staff_detail/<int:id>/', views.view_staff_detail, name='view_staff_detail'),
    path('editstaff_form/<int:id>/', views.editstaff_form, name='editstaff_form'),
    path('staffProfile/', views.staffProfile, name='staffProfile'),
    path('delete/<int:id>/', views.delete_staff, name='delete_staff'),
    path('check_username/', views.check_username, name='check_username'),
]