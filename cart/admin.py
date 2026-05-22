from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = ['cake_name', 'quantity', 'unit_price', 'get_subtotal']
    readonly_fields = ['get_subtotal']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'is_active', 'created_at', 'get_total_price']
    list_filter = ['is_active']
    inlines = [CartItemInline]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cake_name', 'quantity', 'unit_price', 'cart']