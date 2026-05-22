from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from cart.models import Cart, CartItem
from .models import Order, OrderItem
import json


def home(request):
    """Homepage"""
    featured_cakes = [
        {'name': 'Chocolate Delight', 'price': 599, 'image': 'cake1.jpg', 'category': 'Birthday', 'rating': 4.8},
        {'name': 'Red Velvet Dream', 'price': 799, 'image': 'cake2.jpg', 'category': 'Anniversary', 'rating': 4.9},
        {'name': 'Butterscotch Bliss', 'price': 649, 'image': 'cake3.jpg', 'category': 'Birthday', 'rating': 4.7},
        {'name': 'Strawberry Surprise', 'price': 699, 'image': 'cake4.jpg', 'category': 'Wedding', 'rating': 4.8},
        {'name': 'Vanilla Elegance', 'price': 549, 'image': 'cake5.jpg', 'category': 'Birthday', 'rating': 4.6},
        {'name': 'Pineapple Paradise', 'price': 599, 'image': 'cake6.jpg', 'category': 'Party', 'rating': 4.5},
    ]
    
    categories = [
        {'name': 'Birthday Cakes', 'icon': '🎂', 'slug': 'birthday'},
        {'name': 'Wedding Cakes', 'icon': '💍', 'slug': 'wedding'},
        {'name': 'Anniversary Cakes', 'icon': '💝', 'slug': 'anniversary'},
        {'name': 'Chocolate Cakes', 'icon': '🍫', 'slug': 'chocolate'},
        {'name': 'Photo Cakes', 'icon': '📸', 'slug': 'photo'},
        {'name': 'Cartoon Cakes', 'icon': '🦄', 'slug': 'cartoon'},
    ]
    
    context = {
        'featured_cakes': featured_cakes,
        'categories': categories,
    }
    return render(request, 'home.html', context)


def customize(request):
    """Cake customization page"""
    flavors = ['Chocolate', 'Vanilla', 'Butterscotch', 'Red Velvet', 'Pineapple', 'Strawberry']
    sizes = ['500g (4-6 people)', '1kg (8-10 people)', '2kg (15-20 people)', '3kg (25-30 people)']
    shapes = ['Round', 'Square', 'Heart', 'Rectangle']
    cream_types = ['Whipped Cream', 'Buttercream', 'Fondant', 'Cream Cheese']
    toppings = ['Fresh Fruits', 'Chocolate Chips', 'Sprinkles', 'Nuts', 'Edible Flowers', 'Oreo Crumbles']
    
    context = {
        'flavors': flavors,
        'sizes': sizes,
        'shapes': shapes,
        'cream_types': cream_types,
        'toppings': toppings,
    }
    return render(request, 'customize.html', context)


@login_required
def checkout(request):
    """Checkout page"""
    cart = Cart.objects.filter(user=request.user, is_active=True).first()
    
    if not cart or cart.get_total_items() == 0:
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart_detail')
    
    if request.method == 'POST':
        delivery_address = request.POST.get('delivery_address', '')
        delivery_city = request.POST.get('delivery_city', 'Mumbai')
        delivery_state = request.POST.get('delivery_state', 'Maharashtra')
        delivery_pincode = request.POST.get('delivery_pincode', '400001')
        delivery_date = request.POST.get('delivery_date')
        delivery_slot = request.POST.get('delivery_slot', 'MORNING')
        delivery_instructions = request.POST.get('delivery_instructions', '')
        
        if not delivery_date:
            delivery_date = timezone.now().date() + timezone.timedelta(days=1)
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            delivery_address=delivery_address,
            delivery_city=delivery_city,
            delivery_state=delivery_state,
            delivery_pincode=delivery_pincode,
            delivery_date=delivery_date,
            delivery_slot=delivery_slot,
            delivery_instructions=delivery_instructions,
            subtotal=cart.get_total_price(),
            delivery_charge=cart.get_delivery_charge(),
            total_amount=cart.get_grand_total(),
        )
        
        # Create order items from cart
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                cake_name=cart_item.cake_name,
                cake_image=cart_item.cake_image,
                flavor=cart_item.flavor,
                size=cart_item.size,
                shape=cart_item.shape,
                cream_type=cart_item.cream_type,
                toppings=cart_item.toppings,
                message_on_cake=cart_item.message_on_cake,
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
                subtotal=cart_item.get_subtotal()
            )
        
        # Deactivate cart
        cart.is_active = False
        cart.save()
        
        messages.success(request, f'Order #{order.order_number} placed successfully! 🎂')
        return redirect('order_confirmation', order_number=order.order_number)
    
    context = {
        'cart': cart,
        'cart_items': cart.items.all(),
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_confirmation(request, order_number):
    """Order confirmation page"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    context = {
        'order': order,
        'order_items': order.items.all(),
    }
    return render(request, 'orders/order_confirm.html', context)


@login_required
def order_history(request):
    """User's order history"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {'orders': orders}
    return render(request, 'orders/order_history.html', context)


@login_required
def track_order(request, order_number):
    """Track order status"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    tracking_steps = [
        {'label': 'Order Placed', 'status': 'PENDING', 'icon': 'fa-clipboard-list'},
        {'label': 'Confirmed', 'status': 'CONFIRMED', 'icon': 'fa-check-circle'},
        {'label': 'Baking', 'status': 'BAKING', 'icon': 'fa-fire'},
        {'label': 'Ready', 'status': 'READY', 'icon': 'fa-birthday-cake'},
        {'label': 'Out for Delivery', 'status': 'OUT_FOR_DELIVERY', 'icon': 'fa-truck'},
        {'label': 'Delivered', 'status': 'DELIVERED', 'icon': 'fa-home'},
    ]
    
    current_step = 1
    for i, step in enumerate(tracking_steps):
        if step['status'] == order.order_status:
            current_step = i + 1
            break
    
    context = {
        'order': order,
        'tracking_steps': tracking_steps,
        'current_step': current_step,
    }
    return render(request, 'orders/track_order.html', context)