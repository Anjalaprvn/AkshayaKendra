
from django.contrib import admin
from django.urls import path
from django.conf.urls import url,include
from accepted_service import views

urlpatterns = [
    path('accept_request/<int:id>/', views.accept_request),
    path('commited_work/', views.commited_work),
    path('complete_request/<int:id>/', views.complete_request, name='complete_request'),
    path('reject_request/<int:id>/', views.reject_request, name='reject_request'),
    path('view_committed_application/<int:id>/', views.view_committed_application, name='view_committed_application'),
    path('view_completed_work/',views.view_completed_work,name='view_completed_work'),
]


