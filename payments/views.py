from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from orders.models import Order
from .models import Payment
import json


@login_required
def process_payment(request, order_number):
    """Process payment for an order"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'RAZORPAY')
        
        # Create payment record
        payment = Payment.objects.create(
            order=order,
            payment_method=payment_method,
            amount=order.total_amount
        )
        
        # For Cash on Delivery
        if payment_method == 'COD':
            payment.status = 'SUCCESS'
            payment.transaction_id = f"COD-{order.order_number}"
            payment.save()
            
            order.payment_status = 'PAID'
            order.order_status = 'CONFIRMED'
            order.save()
            
            messages.success(request, f'Order confirmed! Pay ₹{order.total_amount} on delivery.')
            return redirect('order_confirmation', order_number=order.order_number)
        
        # For online payments
        return render(request, 'payments/gateway.html', {
            'order': order,
            'payment': payment,
            'payment_method': payment_method,
        })
    
    return render(request, 'payments/checkout.html', {'order': order})


@csrf_exempt
def payment_callback(request):
    """Handle payment gateway callback"""
    if request.method == 'POST':
        data = json.loads(request.body)
        payment_id = data.get('payment_id')
        order_number = data.get('order_number')
        status = data.get('status')
        
        try:
            order = Order.objects.get(order_number=order_number)
            payment = Payment.objects.get(order=order)
            
            payment.payment_id = payment_id
            payment.transaction_id = data.get('transaction_id', '')
            
            if status == 'success':
                payment.status = 'SUCCESS'
                order.payment_status = 'PAID'
                order.order_status = 'CONFIRMED'
                messages.success(None, f'Payment successful for Order #{order_number}! ✅')
            else:
                payment.status = 'FAILED'
                order.payment_status = 'FAILED'
            
            payment.save()
            order.save()
            
            return JsonResponse({'success': True})
            
        except Order.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Order not found'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})


@login_required
def payment_status(request, order_number):
    """Check payment status"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    payment = Payment.objects.filter(order=order).first()
    
    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'payments/status.html', context)