from django.urls import path

from . import views

urlpatterns = [
    path('', views.daily_orders, name='daily_orders'),
]
