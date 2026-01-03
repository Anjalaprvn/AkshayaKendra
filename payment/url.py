from django.urls import path
from payment import views


urlpatterns = [
    path('postpaymentbyuser/<int:id>/', views.postpaymentbyuser, name='postpaymentbyuser'),
    path('receipt/<int:id>/', views.receipt, name='receipt'),
    path('viewAllPaymentByAdmin/', views.viewAllPaymentByAdmin, name='viewAllPaymentByAdmin'),
    path('viewAllPaymentByUser/', views.viewAllPaymentByUser, name='viewAllPaymentByUser'),
]
