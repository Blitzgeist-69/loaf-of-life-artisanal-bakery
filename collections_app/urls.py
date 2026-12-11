from django.urls import path

from . import views

urlpatterns = [
    path('', views.slot_list, name='slot_list'),
    path('<int:slot_id>/edit/', views.edit_slot, name='edit_slot'),
    path('<int:slot_id>/delete/', views.delete_slot, name='delete_slot'),
]
