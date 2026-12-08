# Adapted from Code Institute's Boutique Ado walkthrough

from django.urls import path
from . import views

urlpatterns = [
    path('', views.profile, name='profile'),
    path('order_history/<order_number>', views.order_history,
         name='order_history'),
    path('order_history/<order_number>/change_slot/', views.change_slot,
         name='change_slot'),
    path('order_history/<order_number>/cancel/', views.cancel_order,
         name='cancel_order'),
]
