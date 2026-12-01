
from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),

    path(
        'wallet/',
        views.admin_wallet_requests,
        name='admin_wallet_requests'
    ),

    path(
        'wallet/review/<int:request_id>/',
        views.review_wallet_request,
        name='review_wallet_request'
    ),
    path('users/', views.admin_users, name='admin_users'),
    path('users/toggle/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),

    path('matches/', views.admin_matches, name='admin_matches'),
     path(
    'matches/toggle/<int:match_id>/',
    views.toggle_match_published,
    name='toggle_match_published'
       ),

    path(
    'matches/<int:match_id>/markets/',
    views.admin_market_management,
    name='admin_market_management'
),   
]
