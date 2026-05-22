from django.urls import path
from . import views

urlpatterns = [
    path('process/<str:order_number>/', views.process_payment, name='process_payment'),
    path('callback/', views.payment_callback, name='payment_callback'),
    path('status/<str:order_number>/', views.payment_status, name='payment_status'),
]