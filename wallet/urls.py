
from django.urls import path
from . import views

urlpatterns = [
    path('', views.wallet_home, name='wallet'),
    path('request/', views.create_wallet_request, name='create_wallet_request'),
]
