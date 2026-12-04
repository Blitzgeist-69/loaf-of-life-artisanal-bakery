# Adapted from Code Institute's Boutique Ado walkthrough

from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home')
]
