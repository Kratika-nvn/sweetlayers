from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ['cake_name', 'quantity', 'unit_price', 'subtotal', 'flavor', 'size', 'shape']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'total_amount', 'order_status', 'payment_status', 'delivery_date', 'created_at']
    list_filter = ['order_status', 'payment_status', 'delivery_slot']
    search_fields = ['order_number', 'user__username', 'user__email']
    inlines = [OrderItemInline]
    readonly_fields = ['order_number', 'created_at', 'updated_at']


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['cake_name', 'order', 'quantity', 'unit_price', 'subtotal']