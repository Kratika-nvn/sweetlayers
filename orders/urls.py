from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('customize/', views.customize, name='customize'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/<str:order_number>/', views.order_confirmation, name='order_confirmation'),
    path('order-history/', views.order_history, name='order_history'),
    path('track-order/<str:order_number>/', views.track_order, name='track_order'),
]