"""akshaya URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from temp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('feedback/', include('feedback.url')),
    path('login/', include('login.url')),
    path('output_document/', include('output_document.url')),
    path('payment/', include('payment.url')),
    path('requested_service/', include('requested_service.url')),
    path('service/', include('service.url')),
    path('staff/', include('staff.url')),
    path('temp/', include('temp.url')),
    path('user/', include('user.url')),
    path('accepted_service/', include('accepted_service.urls')),
    path('document/', include('document.urls')),
    path('', views.mainpage, name='mainpage'),
]

if settings.DEBUG:  # only for development
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

