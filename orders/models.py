from django.db import models
from django.contrib.auth.models import User
import random
import string
from django.utils import timezone


class Order(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('BAKING', 'Baking'),
        ('READY', 'Ready'),
        ('OUT_FOR_DELIVERY', 'Out for Delivery'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    DELIVERY_SLOT_CHOICES = [
        ('MORNING', 'Morning (9 AM - 12 PM)'),
        ('AFTERNOON', 'Afternoon (1 PM - 5 PM)'),
        ('EVENING', 'Evening (6 PM - 9 PM)'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('FAILED', 'Failed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=20, unique=True, editable=False)
    
    delivery_address = models.TextField()
    delivery_city = models.CharField(max_length=100, default='Mumbai')
    delivery_state = models.CharField(max_length=100, default='Maharashtra')
    delivery_pincode = models.CharField(max_length=10, default='400001')
    delivery_date = models.DateField()
    delivery_slot = models.CharField(max_length=20, choices=DELIVERY_SLOT_CHOICES)
    delivery_instructions = models.TextField(blank=True, null=True)
    
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_charge = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='PENDING')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"SWT-{timezone.now().year}-{''.join(random.choices(string.ascii_uppercase + string.digits, k=6))}"
        super().save(*args, **kwargs)

    def get_status_icon(self):
        icons = {
            'PENDING': '⏳',
            'CONFIRMED': '✅',
            'BAKING': '👨‍🍳',
            'READY': '🎂',
            'OUT_FOR_DELIVERY': '🚚',
            'DELIVERED': '🎉',
            'CANCELLED': '❌',
        }
        return icons.get(self.order_status, '')


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    cake_name = models.CharField(max_length=200)
    cake_image_url = models.CharField(max_length=500, blank=True)  # Changed to URL field
    flavor = models.CharField(max_length=100, blank=True)
    size = models.CharField(max_length=50, blank=True)
    shape = models.CharField(max_length=50, blank=True)
    cream_type = models.CharField(max_length=100, blank=True)
    toppings = models.TextField(blank=True)
    message_on_cake = models.CharField(max_length=200, blank=True)
    design_image_url = models.CharField(max_length=500, blank=True)  # Changed to URL field
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.cake_name} x {self.quantity}"