from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from django.contrib import messages
from .models import Customer, Product, Order, OrderItem, Inventory, Merchant, ProductInput, ProductImage


# Import sync functions
def sync_product_to_shopify_admin(product):
    """Sync product to Shopify from admin."""
    from .views import sync_product_to_shopify
    success, shopify_id, error = sync_product_to_shopify(product)
    if success and shopify_id:
        product.shopify_id = shopify_id
        product.save(update_fields=['shopify_id'])
    return success, error


def delete_product_from_shopify_admin(shopify_id):
    """Delete product from Shopify from admin."""
    from .views import delete_product_from_shopify
    return delete_product_from_shopify(shopify_id)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Admin for Customer model with real-time Shopify data display."""
    list_display = ('shopify_id', 'customer_name', 'customer_email', 'orders_count', 'total_spent', 'created_at')
    search_fields = ('shopify_id',)
    readonly_fields = ('shopify_id', 'created_at', 'updated_at', 'shopify_data_display')
    actions = ['sync_from_shopify']
    
    fieldsets = (
        ('Shopify Reference', {
            'fields': ('shopify_id',),
            'description': 'This is a reference to the Shopify customer. Click "Sync from Shopify" to fetch latest data.'
        }),
        ('Real-Time Shopify Data', {
            'fields': ('shopify_data_display',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
    
    def customer_name(self, obj):
        """Fetch and display customer name from Shopify."""
        from .views import fetch_customer_from_shopify
        customer_data = fetch_customer_from_shopify(obj.shopify_id)
        if customer_data:
            first_name = customer_data.get('first_name', '')
            last_name = customer_data.get('last_name', '')
            name = f"{first_name} {last_name}".strip()
            return name if name else "—"
        return "❌ Not found in Shopify"
    customer_name.short_description = "Name"
    
    def customer_email(self, obj):
        """Fetch and display customer email from Shopify."""
        from .views import fetch_customer_from_shopify
        customer_data = fetch_customer_from_shopify(obj.shopify_id)
        if customer_data:
            return customer_data.get('email', '—')
        return "—"
    customer_email.short_description = "Email"
    
    def orders_count(self, obj):
        """Fetch and display orders count from Shopify."""
        from .views import fetch_customer_from_shopify
        customer_data = fetch_customer_from_shopify(obj.shopify_id)
        if customer_data:
            return customer_data.get('orders_count', 0)
        return 0
    orders_count.short_description = "Orders"
    
    def total_spent(self, obj):
        """Fetch and display total spent from Shopify."""
        from .views import fetch_customer_from_shopify
        customer_data = fetch_customer_from_shopify(obj.shopify_id)
        if customer_data:
            spent = customer_data.get('total_spent', '0')
            return f"${spent}"
        return "$0"
    total_spent.short_description = "Total Spent"
    
    def shopify_data_display(self, obj):
        """Display full Shopify customer data."""
        from .views import fetch_customer_from_shopify
        customer_data = fetch_customer_from_shopify(obj.shopify_id)
        
        if not customer_data:
            return format_html('<div style="color: red; font-weight: bold;">❌ Customer not found in Shopify</div>')
        
        html = '<div style="background: #f8f9fa; padding: 15px; border-radius: 8px; font-family: monospace;">'
        html += f'<p><strong>Name:</strong> {customer_data.get("first_name", "")} {customer_data.get("last_name", "")}</p>'
        html += f'<p><strong>Email:</strong> {customer_data.get("email", "—")}</p>'
        html += f'<p><strong>Phone:</strong> {customer_data.get("phone", "—")}</p>'
        html += f'<p><strong>Orders Count:</strong> {customer_data.get("orders_count", 0)}</p>'
        html += f'<p><strong>Total Spent:</strong> ${customer_data.get("total_spent", "0")}</p>'
        html += f'<p><strong>State:</strong> {customer_data.get("state", "—").title()}</p>'
        html += f'<p><strong>Tags:</strong> {customer_data.get("tags", "—")}</p>'
        html += '</div>'
        return format_html(html)
    shopify_data_display.short_description = "Shopify Data"
    
    def sync_from_shopify(self, request, queryset):
        """Sync selected customers from Shopify."""
        from .views import fetch_all_customers_from_shopify
        shopify_customers = fetch_all_customers_from_shopify()
        
        synced = 0
        for customer_data in shopify_customers:
            shopify_id = customer_data.get('id')
            if shopify_id:
                Customer.objects.get_or_create(shopify_id=shopify_id)
                synced += 1
        
        messages.success(request, f'✓ Synced {synced} customers from Shopify!')
    sync_from_shopify.short_description = "⬇️ Sync ALL customers from Shopify"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin for Product model with real-time Shopify data display."""
    list_display = ('shopify_id', 'product_title', 'product_vendor', 'product_status', 'product_price', 'inventory_qty', 'merchant')
    list_filter = ('merchant',)
    search_fields = ('shopify_id',)
    readonly_fields = ('shopify_id', 'created_at', 'updated_at', 'shopify_data_display')
    autocomplete_fields = ['merchant']
    actions = ['sync_from_shopify', 'delete_from_shopify']
    
    fieldsets = (
        ('Shopify Reference', {
            'fields': ('shopify_id', 'merchant'),
            'description': 'This is a reference to the Shopify product. Click "Sync from Shopify" to fetch latest data.'
        }),
        ('Real-Time Shopify Data', {
            'fields': ('shopify_data_display',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
    
    def product_title(self, obj):
        """Fetch and display product title from Shopify."""
        from .views import fetch_product_from_shopify
        product_data = fetch_product_from_shopify(obj.shopify_id)
        if product_data:
            title = product_data.get('title', 'Untitled')
            image = product_data.get('images', [{}])[0].get('src') if product_data.get('images') else None
            if image:
                return format_html(
                    '<div style="display: flex; align-items: center; gap: 10px;">'
                    '<img src="{}" style="width: 40px; height: 40px; object-fit: cover; border-radius: 5px;">'
                    '<strong>{}</strong></div>',
                    image, title
                )
            return title
        return "❌ Not found in Shopify"
    product_title.short_description = "Title"
    
    def product_vendor(self, obj):
        """Fetch and display product vendor from Shopify."""
        from .views import fetch_product_from_shopify
        product_data = fetch_product_from_shopify(obj.shopify_id)
        if product_data:
            return product_data.get('vendor', '—')
        return "—"
    product_vendor.short_description = "Vendor"
    
    def product_status(self, obj):
        """Fetch and display product status from Shopify."""
        from .views import fetch_product_from_shopify
        product_data = fetch_product_from_shopify(obj.shopify_id)
        if product_data:
            status = product_data.get('status', 'active')
            color = {'active': 'green', 'draft': 'orange', 'archived': 'red'}.get(status, 'gray')
            return format_html(
                '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-size: 11px;">{}</span>',
                color, status.upper()
            )
        return "—"
    product_status.short_description = "Status"
    
    def product_price(self, obj):
        """Fetch and display product price from Shopify."""
        from .views import fetch_product_from_shopify
        product_data = fetch_product_from_shopify(obj.shopify_id)
        if product_data:
            variant = product_data.get('variants', [{}])[0]
            price = variant.get('price', '0')
            return f"${price}"
        return "$0"
    product_price.short_description = "Price"
    
    def inventory_qty(self, obj):
        """Fetch and display inventory quantity from Shopify."""
        from .views import fetch_product_from_shopify
        product_data = fetch_product_from_shopify(obj.shopify_id)
        if product_data:
            variant = product_data.get('variants', [{}])[0]
            qty = variant.get('inventory_quantity', 0)
            color = 'red' if qty <= 10 else 'black'
            return format_html('<span style="color: {}; font-weight: bold;">{}</span>', color, qty)
        return 0
    inventory_qty.short_description = "Inventory"
    
    def shopify_data_display(self, obj):
        """Display full Shopify product data."""
        from .views import fetch_product_from_shopify
        product_data = fetch_product_from_shopify(obj.shopify_id)
        
        if not product_data:
            return format_html('<div style="color: red; font-weight: bold;">❌ Product not found in Shopify</div>')
        
        variant = product_data.get('variants', [{}])[0]
        image = product_data.get('images', [{}])[0].get('src') if product_data.get('images') else None
        
        html = '<div style="background: #f8f9fa; padding: 15px; border-radius: 8px;">'
        if image:
            html += f'<img src="{image}" style="max-width: 200px; border-radius: 8px; margin-bottom: 15px;">'
        html += f'<p><strong>Title:</strong> {product_data.get("title", "—")}</p>'
        html += f'<p><strong>Vendor:</strong> {product_data.get("vendor", "—")}</p>'
        html += f'<p><strong>Type:</strong> {product_data.get("product_type", "—")}</p>'
        html += f'<p><strong>Status:</strong> {product_data.get("status", "—").upper()}</p>'
        html += f'<p><strong>Price:</strong> ${variant.get("price", "0")}</p>'
        html += f'<p><strong>SKU:</strong> {variant.get("sku", "—")}</p>'
        html += f'<p><strong>Inventory:</strong> {variant.get("inventory_quantity", 0)} units</p>'
        html += f'<p><strong>Tags:</strong> {product_data.get("tags", "—")}</p>'
        html += f'<p><strong>Created:</strong> {product_data.get("created_at", "—")}</p>'
        html += '</div>'
        return format_html(html)
    shopify_data_display.short_description = "Shopify Data"
    
    def sync_from_shopify(self, request, queryset):
        """Sync all products from Shopify."""
        from .views import fetch_all_products_from_shopify
        shopify_products = fetch_all_products_from_shopify()
        
        synced = 0
        for product_data in shopify_products:
            shopify_id = product_data.get('id')
            if shopify_id:
                Product.objects.get_or_create(shopify_id=shopify_id)
                synced += 1
        
        messages.success(request, f'✓ Synced {synced} products from Shopify!')
    sync_from_shopify.short_description = "⬇️ Sync ALL products from Shopify"
    
    def delete_from_shopify(self, request, queryset):
        """Delete selected products from Shopify."""
        count = 0
        for product in queryset:
            if product.shopify_id:
                success, error = delete_product_from_shopify_admin(product.shopify_id)
                if success:
                    product.delete()
                    count += 1
        
        if count > 0:
            messages.success(request, f'✓ Deleted {count} products from Shopify!')
    delete_from_shopify.short_description = "🗑️ Delete from Shopify"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Order model with real-time Shopify data display."""
    list_display = ('shopify_id', 'order_number', 'order_customer', 'order_total', 'financial_status', 'fulfillment_status', 'created_at')
    search_fields = ('shopify_id',)
    readonly_fields = ('shopify_id', 'created_at', 'updated_at', 'shopify_data_display')
    autocomplete_fields = ['customer']
    actions = ['sync_from_shopify']
    
    fieldsets = (
        ('Shopify Reference', {
            'fields': ('shopify_id', 'customer'),
            'description': 'This is a reference to the Shopify order. Click "Sync from Shopify" to fetch latest data.'
        }),
        ('Real-Time Shopify Data', {
            'fields': ('shopify_data_display',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
    
    def order_number(self, obj):
        """Fetch and display order number from Shopify."""
        from .views import fetch_order_from_shopify
        order_data = fetch_order_from_shopify(obj.shopify_id)
        if order_data:
            return f"#{order_data.get('order_number', order_data.get('id'))}"
        return "—"
    order_number.short_description = "Order #"
    
    def order_customer(self, obj):
        """Fetch and display customer name from Shopify."""
        from .views import fetch_order_from_shopify
        order_data = fetch_order_from_shopify(obj.shopify_id)
        if order_data:
            customer = order_data.get('customer', {})
            if customer:
                name = f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip()
                return name if name else order_data.get('email', '—')
            return order_data.get('email', '—')
        return "—"
    order_customer.short_description = "Customer"
    
    def order_total(self, obj):
        """Fetch and display order total from Shopify."""
        from .views import fetch_order_from_shopify
        order_data = fetch_order_from_shopify(obj.shopify_id)
        if order_data:
            total = order_data.get('total_price', '0')
            currency = order_data.get('currency', 'USD')
            return f"${total} {currency}"
        return "$0"
    order_total.short_description = "Total"
    
    def financial_status(self, obj):
        """Fetch and display financial status from Shopify."""
        from .views import fetch_order_from_shopify
        order_data = fetch_order_from_shopify(obj.shopify_id)
        if order_data:
            status = order_data.get('financial_status', 'pending')
            colors = {
                'paid': 'green',
                'pending': 'orange',
                'refunded': 'red',
                'partially_refunded': 'orange',
                'voided': 'gray'
            }
            color = colors.get(status, 'gray')
            return format_html(
                '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
                color, status.replace('_', ' ').upper()
            )
        return "—"
    financial_status.short_description = "Payment"
    
    def fulfillment_status(self, obj):
        """Fetch and display fulfillment status from Shopify."""
        from .views import fetch_order_from_shopify
        order_data = fetch_order_from_shopify(obj.shopify_id)
        if order_data:
            status = order_data.get('fulfillment_status')
            if status:
                colors = {
                    'fulfilled': 'green',
                    'partial': 'orange',
                    'unfulfilled': 'red'
                }
                color = colors.get(status, 'gray')
                return format_html(
                    '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
                    color, status.upper()
                )
            return format_html('<span style="color: orange;">UNFULFILLED</span>')
        return "—"
    fulfillment_status.short_description = "Fulfillment"
    
    def shopify_data_display(self, obj):
        """Display full Shopify order data."""
        from .views import fetch_order_from_shopify
        order_data = fetch_order_from_shopify(obj.shopify_id)
        
        if not order_data:
            return format_html('<div style="color: red; font-weight: bold;">❌ Order not found in Shopify</div>')
        
        customer = order_data.get('customer', {})
        html = '<div style="background: #f8f9fa; padding: 15px; border-radius: 8px;">'
        html += f'<p><strong>Order Number:</strong> #{order_data.get("order_number", "—")}</p>'
        html += f'<p><strong>Customer:</strong> {customer.get("first_name", "")} {customer.get("last_name", "")} ({customer.get("email", "—")})</p>'
        html += f'<p><strong>Total:</strong> ${order_data.get("total_price", "0")} {order_data.get("currency", "USD")}</p>'
        html += f'<p><strong>Subtotal:</strong> ${order_data.get("subtotal_price", "0")}</p>'
        html += f'<p><strong>Tax:</strong> ${order_data.get("total_tax", "0")}</p>'
        html += f'<p><strong>Discounts:</strong> ${order_data.get("total_discounts", "0")}</p>'
        html += f'<p><strong>Financial Status:</strong> {order_data.get("financial_status", "—").replace("_", " ").title()}</p>'
        html += f'<p><strong>Fulfillment Status:</strong> {order_data.get("fulfillment_status", "Unfulfilled").title()}</p>'
        html += f'<p><strong>Created:</strong> {order_data.get("created_at", "—")}</p>'
        
        # Line items
        line_items = order_data.get('line_items', [])
        if line_items:
            html += '<p><strong>Items:</strong></p><ul>'
            for item in line_items:
                html += f'<li>{item.get("title")} x {item.get("quantity")} - ${item.get("price")}</li>'
            html += '</ul>'
        
        html += '</div>'
        return format_html(html)
    shopify_data_display.short_description = "Shopify Data"
    
    def sync_from_shopify(self, request, queryset):
        """Sync all orders from Shopify."""
        from .views import fetch_all_orders_from_shopify
        shopify_orders = fetch_all_orders_from_shopify()
        
        synced = 0
        for order_data in shopify_orders:
            shopify_id = order_data.get('id')
            if shopify_id:
                Order.objects.get_or_create(shopify_id=shopify_id)
                synced += 1
        
        messages.success(request, f'✓ Synced {synced} orders from Shopify!')
    sync_from_shopify.short_description = "⬇️ Sync ALL orders from Shopify"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Simplified admin for OrderItem model."""
    list_display = ('id', 'order', 'product', 'shopify_product_id', 'shopify_variant_id', 'created_at')
    search_fields = ('shopify_product_id', 'shopify_variant_id')
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ['order', 'product']


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    """Simplified admin for Inventory model."""
    list_display = ('id', 'product', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ['product']
    
    fieldsets = (
        ('Product', {
            'fields': ('product',),
            'description': 'Inventory tracking reference. All inventory data is fetched from Shopify in real-time.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )


@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    """Admin for Merchant model."""
    list_display = ('id', 'business_name', 'user_link', 'email', 'phone', 'total_products', 'created_at')
    list_filter = (('created_at', admin.DateFieldListFilter),)
    search_fields = ('business_name', 'email', 'phone', 'user__username')
    readonly_fields = ('created_at', 'updated_at', 'total_products', 'active_products')
    autocomplete_fields = ['user']
    
    fieldsets = (
        ('User Account', {
            'fields': ('user',)
        }),
        ('Business Information', {
            'fields': ('business_name', 'email', 'phone', 'address')
        }),
        ('Statistics', {
            'fields': ('total_products', 'active_products'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_link(self, obj):
        url = reverse('admin:auth_user_change', args=[obj.user.id])
        return format_html('<a href="{}">{}</a>', url, obj.user.username)
    user_link.short_description = "User"
    user_link.admin_order_field = 'user'


@admin.register(ProductInput)
class ProductInputAdmin(admin.ModelAdmin):
    """Admin for ProductInput model."""
    list_display = ('id', 'merchant_link', 'raw_text_preview', 'processed_badge', 'product_link', 'created_at')
    list_filter = ('processed', ('created_at', admin.DateFieldListFilter))
    search_fields = ('merchant__business_name', 'raw_text')
    readonly_fields = ('created_at',)
    autocomplete_fields = ['merchant', 'product']
    
    fieldsets = (
        ('Input Information', {
            'fields': ('merchant', 'raw_text', 'processed')
        }),
        ('Generated Product', {
            'fields': ('product',)
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def merchant_link(self, obj):
        url = reverse('admin:shopify_integration_merchant_change', args=[obj.merchant.id])
        return format_html('<a href="{}">{}</a>', url, obj.merchant.business_name)
    merchant_link.short_description = "Merchant"
    merchant_link.admin_order_field = 'merchant'
    
    def raw_text_preview(self, obj):
        preview = obj.raw_text[:100]
        if len(obj.raw_text) > 100:
            preview += "..."
        return preview
    raw_text_preview.short_description = "Text Preview"
    
    def processed_badge(self, obj):
        if obj.processed:
            return format_html('<span style="background-color: green; color: white; padding: 3px 10px; border-radius: 3px;">✓ Processed</span>')
        return format_html('<span style="background-color: orange; color: white; padding: 3px 10px; border-radius: 3px;">⏳ Pending</span>')
    processed_badge.short_description = "Status"
    processed_badge.admin_order_field = 'processed'
    
    def product_link(self, obj):
        if obj.product:
            url = reverse('admin:shopify_integration_product_change', args=[obj.product.shopify_id])
            return format_html('<a href="{}">Product {}</a>', url, obj.product.shopify_id)
        return "—"
    product_link.short_description = "Product"


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """Admin for ProductImage model."""
    list_display = ('id', 'product_link', 'image_thumbnail', 'is_primary', 'alt_text', 'created_at')
    list_filter = ('is_primary', ('created_at', admin.DateFieldListFilter))
    search_fields = ('alt_text',)
    readonly_fields = ('created_at', 'image_preview')
    autocomplete_fields = ['product']
    
    fieldsets = (
        ('Product', {
            'fields': ('product',)
        }),
        ('Image', {
            'fields': ('image', 'image_preview', 'alt_text', 'is_primary')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def product_link(self, obj):
        url = reverse('admin:shopify_integration_product_change', args=[obj.product.shopify_id])
        return format_html('<a href="{}">Product {}</a>', url, obj.product.shopify_id)
    product_link.short_description = "Product"
    
    def image_thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 5px;" />', obj.image.url)
        return "—"
    image_thumbnail.short_description = "Thumbnail"
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-width: 300px; max-height: 300px; border-radius: 10px;" />', obj.image.url)
        return "—"
    image_preview.short_description = "Preview"


# Customize admin site
admin.site.site_header = "Shopify Integration Admin 🛍️"
admin.site.site_title = "Shopify Admin"
admin.site.index_title = "Welcome to Shopify Real-Time Integration Dashboard"
