"""
loaf_of_life URL Configuration
"""
from django.contrib import admin
from django.urls import path, include  # to include the allauth urls
from django.conf import settings
from django.conf.urls.static import static

# Adapted from Code Institute's Boutique Ado walkthrough

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('', include('home.urls')),
    path('products/', include('products.urls')),
    path('bag/', include('bag.urls')),
    path('checkout/', include('checkout.urls')),
    path('profile/', include('profiles.urls')),
    path('reviews/', include('reviews.urls')),
    path('staff/slots/', include('collections_app.urls')),
    path('staff/orders/', include('checkout.staff_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
