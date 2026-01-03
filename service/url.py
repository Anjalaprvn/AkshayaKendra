from django.urls import path
from service import views

urlpatterns = [
    path('add_service/', views.add_service, name='add_service'),
    path('userservice_view/', views.userservice_view, name='userservice_view'),
    path('service_adminview/', views.service_adminview, name='service_adminview'),
    path('ServiceView/<int:id>/', views.singleservicebyadmin, name='service_view'),
    path('view_editservice/<int:id>/', views.view_editservice, name='view_editservice'),
    path('edit/<int:id>/', views.edit_service, name='edit_service'),
    path('delete_service/<int:id>/', views.delete_service, name='delete_service'),
]
