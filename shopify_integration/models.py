from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User


class Merchant(models.Model):
    """Merchant model for multi-tenant support."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='merchant')
    business_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Merchant'
        verbose_name_plural = 'Merchants'

    def __str__(self):
        return self.business_name

    @property
    def total_products(self):
        return self.products.count()

    @property
    def active_products(self):
        return self.products.filter(status='active').count()


class ProductInput(models.Model):
    """Store raw product input text from merchants before processing."""
    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name='product_inputs')
    raw_text = models.TextField(help_text="Raw text input from merchant")
    created_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True, blank=True, related_name='inputs')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product Input'
        verbose_name_plural = 'Product Inputs'

    def __str__(self):
        return f"Input by {self.merchant.business_name} at {self.created_at}"


class ProductImage(models.Model):
    """Store product images uploaded by merchants."""
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='product_images/')
    alt_text = models.CharField(max_length=255, blank=True, null=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', '-created_at']
        verbose_name = 'Product Image'
        verbose_name_plural = 'Product Images'

    def __str__(self):
        return f"Image for {self.product.title}"


class Customer(models.Model):
    """Customer model - stores only Shopify ID as reference."""
    shopify_id = models.BigIntegerField(unique=True, primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'

    def __str__(self):
        return f"Customer {self.shopify_id}"


class Product(models.Model):
    """Product model - stores only Shopify ID and merchant reference."""
    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name='products', null=True, blank=True)
    shopify_id = models.BigIntegerField(unique=True, primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def __str__(self):
        return f"Product {self.shopify_id}"


class Order(models.Model):
    """Order model - stores only Shopify ID as reference."""
    shopify_id = models.BigIntegerField(unique=True, primary_key=True)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'

    def __str__(self):
        return f"Order {self.shopify_id}"


class OrderItem(models.Model):
    """Order line items - minimal tracking."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_items')
    shopify_product_id = models.BigIntegerField(null=True, blank=True)
    shopify_variant_id = models.BigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def __str__(self):
        return f"Item in Order {self.order.shopify_id}"


class Inventory(models.Model):
    """Inventory tracking - minimal local tracking."""
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Inventory'
        verbose_name_plural = 'Inventories'

    def __str__(self):
        return f"Inventory for Product {self.product.shopify_id}"
