from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Cart #{self.id}"

    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())

    def get_total_price(self):
        return sum(item.get_subtotal() for item in self.items.all())

    def get_delivery_charge(self):
        total = self.get_total_price()
        return 0 if total >= 1000 else 100

    def get_grand_total(self):
        return self.get_total_price() + self.get_delivery_charge()


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    cake_name = models.CharField(max_length=200)
    cake_image_url = models.CharField(max_length=500, blank=True)  # Changed to URL field
    cake_description = models.TextField(blank=True)
    flavor = models.CharField(max_length=100, blank=True)
    size = models.CharField(max_length=50, blank=True)
    shape = models.CharField(max_length=50, blank=True)
    cream_type = models.CharField(max_length=100, blank=True)
    toppings = models.TextField(blank=True)
    message_on_cake = models.CharField(max_length=200, blank=True)
    design_image_url = models.CharField(max_length=500, blank=True)  # Changed to URL field
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.cake_name} x {self.quantity}"

    def get_subtotal(self):
        return self.unit_price * self.quantity

    def get_toppings_list(self):
        if self.toppings:
            return [t.strip() for t in self.toppings.split(',')]
        return []