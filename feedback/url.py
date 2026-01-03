from django.urls import path
from feedback import views

urlpatterns = [
    path('post_feedback/<int:id>/', views.post_feedback, name='post_feedback'),
    path('view_feedback/', views.view_feedback, name='view_feedback'),
    path('view_userfeedback/', views.view_userfeedback, name='view_userfeedback'),
]
