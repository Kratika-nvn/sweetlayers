from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default='🎂')  # emoji icon

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"


class Cake(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    rating = models.FloatField(default=0.0)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    image = models.ImageField(upload_to='cake_images/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class CustomCake(models.Model):
    SHAPE_CHOICES = [
        ('round', 'Round'),
        ('square', 'Square'),
        ('heart', 'Heart'),
        ('tier', 'Multi-Tier'),
    ]

    FLAVOR_CHOICES = [
        ('chocolate', 'Chocolate'),
        ('vanilla', 'Vanilla'),
        ('red_velvet', 'Red Velvet'),
        ('butterscotch', 'Butterscotch'),
        ('pineapple', 'Pineapple'),
        ('strawberry', 'Strawberry'),
    ]

    SIZE_CHOICES = [
        ('small', 'Small (500g)'),
        ('medium', 'Medium (1kg)'),
        ('large', 'Large (2kg)'),
        ('xlarge', 'X-Large (3kg)'),
    ]

    user_name = models.CharField(max_length=200, blank=True)
    shape = models.CharField(max_length=20, choices=SHAPE_CHOICES, default='round')
    flavor = models.CharField(max_length=20, choices=FLAVOR_CHOICES, default='chocolate')
    size = models.CharField(max_length=20, choices=SIZE_CHOICES, default='medium')
    message = models.CharField(max_length=200, blank=True)  # message on cake
    special_instructions = models.TextField(blank=True)
    total_price = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Custom Cake - {self.flavor} ({self.size})"


class CartItem(models.Model):
    cake = models.ForeignKey(Cake, on_delete=models.CASCADE, null=True, blank=True)
    custom_cake = models.ForeignKey(CustomCake, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def get_total_price(self):
        if self.cake:
            return self.cake.price * self.quantity
        elif self.custom_cake:
            return self.custom_cake.total_price * self.quantity
        return 0

    def __str__(self):
        if self.cake:
            return f"{self.cake.name} x {self.quantity}"
        return f"Custom Cake x {self.quantity}"