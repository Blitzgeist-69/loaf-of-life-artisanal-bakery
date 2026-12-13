# Adapted from Code Institute's Boutique Ado walkthrough

from django.urls import path
from . import views

urlpatterns = [
    path('', views.view_bag, name='view_bag'),
    path('add/<item_id>/', views.add_to_bag, name='add_to_bag'),
    path('adjust/', views.adjust_bag, name='adjust_bag'),
    path('remove/', views.remove_from_bag, name='remove_from_bag'),
    path('discount/', views.apply_discount, name='apply_discount'),
    path('discount/remove/', views.remove_discount, name='remove_discount'),
]
