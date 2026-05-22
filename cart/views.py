from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Cart, CartItem
import json


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(
            user=request.user,
            is_active=True
        )
    else:
        if not request.session.session_key:
            request.session.create()
        session_id = request.session.session_key
        cart, created = Cart.objects.get_or_create(
            session_id=session_id,
            is_active=True,
            defaults={'user': None}
        )
    return cart


def cart_detail(request):
    cart = get_or_create_cart(request)
    cart_items = cart.items.all()
    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'cart/cart.html', context)


@csrf_exempt
def add_to_cart(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        cart = get_or_create_cart(request)
        
        cake_name = data.get('cake_name', 'Custom Cake')
        unit_price = float(data.get('unit_price', 500))
        quantity = int(data.get('quantity', 1))
        flavor = data.get('flavor', '')
        size = data.get('size', '')
        shape = data.get('shape', '')
        cream_type = data.get('cream_type', '')
        toppings = data.get('toppings', '')
        message = data.get('message', '')
        
        cart_item = CartItem.objects.create(
            cart=cart,
            cake_name=cake_name,
            flavor=flavor,
            size=size,
            shape=shape,
            cream_type=cream_type,
            toppings=toppings,
            message_on_cake=message,
            quantity=quantity,
            unit_price=unit_price
        )
        
        return JsonResponse({
            'success': True,
            'message': f'{cake_name} added to cart!',
            'cart_count': cart.get_total_items(),
            'cart_total': str(cart.get_total_price())
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})


@csrf_exempt
def update_cart_item(request, item_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        cart_item = get_object_or_404(CartItem, id=item_id)
        action = data.get('action')
        
        if action == 'increase':
            cart_item.quantity += 1
        elif action == 'decrease':
            cart_item.quantity -= 1
        
        if cart_item.quantity <= 0:
            cart_item.delete()
            return JsonResponse({'success': True, 'removed': True})
        
        cart_item.save()
        cart = cart_item.cart
        
        return JsonResponse({
            'success': True,
            'quantity': cart_item.quantity,
            'subtotal': str(cart_item.get_subtotal()),
            'cart_total': str(cart.get_total_price()),
            'cart_count': cart.get_total_items(),
            'grand_total': str(cart.get_grand_total()),
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})


def remove_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    messages.success(request, 'Item removed from cart')
    return redirect('cart_detail')


def clear_cart(request):
    cart = get_or_create_cart(request)
    cart.items.all().delete()
    messages.info(request, 'Cart cleared')
    return redirect('cart_detail')


@csrf_exempt
def apply_coupon(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        code = data.get('code', '').upper()
        
        cart = get_or_create_cart(request)
        order_total = float(cart.get_total_price())
        
        valid_coupons = {
            'SWEET10': 10,
            'CAKE20': 20,
            'FIRST50': 50,
            'WELCOME': 15,
        }
        
        if code in valid_coupons:
            discount_value = valid_coupons[code]
            
            if discount_value <= 100:
                discount = order_total * discount_value / 100
            else:
                discount = discount_value
            
            request.session['coupon_code'] = code
            request.session['coupon_discount'] = float(discount)
            
            new_total = order_total + float(cart.get_delivery_charge()) - discount
            
            return JsonResponse({
                'success': True,
                'message': f'Coupon applied! You saved Rs.{discount:.2f}',
                'discount': str(discount),
                'new_total': str(round(new_total, 2)),
            })
        else:
            return JsonResponse({'success': False, 'error': 'Invalid coupon code'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})