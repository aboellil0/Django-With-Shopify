"""
Views for Shopify Integration - Real-time data fetching from Shopify.
All data is fetched directly from Shopify API on every request.
"""
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.db.models import Q, Sum, Count
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.utils.text import slugify
from .models import Product, Customer, Order, OrderItem, Inventory, Merchant, ProductInput, ProductImage
import base64


def get_shopify_headers():
    """Get headers for Shopify API requests."""
    return {
        'Content-Type': 'application/json',
        'X-Shopify-Access-Token': settings.SHOPIFY_ACCESS_TOKEN,
    }


def get_shopify_api_url(endpoint):
    """Build the full Shopify API URL."""
    store_url = settings.SHOPIFY_STORE_URL.replace('https://', '').replace('http://', '').rstrip('/')
    api_version = settings.SHOPIFY_API_VERSION
    return f"https://{store_url}/admin/api/{api_version}/{endpoint}"


def fetch_product_from_shopify(shopify_id):
    """Fetch a single product from Shopify by ID."""
    url = get_shopify_api_url(f'products/{shopify_id}.json')
    headers = get_shopify_headers()
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get('product', {})
    except:
        return None


def fetch_all_products_from_shopify(limit=250):
    """Fetch all products from Shopify."""
    url = get_shopify_api_url(f'products.json?limit={limit}')
    headers = get_shopify_headers()
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get('products', [])
    except:
        return []


def fetch_customer_from_shopify(shopify_id):
    """Fetch a single customer from Shopify by ID."""
    url = get_shopify_api_url(f'customers/{shopify_id}.json')
    headers = get_shopify_headers()
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get('customer', {})
    except:
        return None


def fetch_all_customers_from_shopify(limit=250):
    """Fetch all customers from Shopify."""
    url = get_shopify_api_url(f'customers.json?limit={limit}')
    headers = get_shopify_headers()
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get('customers', [])
    except:
        return []


def fetch_order_from_shopify(shopify_id):
    """Fetch a single order from Shopify by ID."""
    url = get_shopify_api_url(f'orders/{shopify_id}.json')
    headers = get_shopify_headers()
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get('order', {})
    except:
        return None


def fetch_all_orders_from_shopify(limit=250, status='any'):
    """Fetch all orders from Shopify."""
    url = get_shopify_api_url(f'orders.json?limit={limit}&status={status}')
    headers = get_shopify_headers()
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get('orders', [])
    except:
        return []


def sync_product_to_shopify(product_data, shopify_id=None):
    """Create or update a product on Shopify."""
    headers = get_shopify_headers()
    
    if shopify_id:
        # Update existing product
        url = get_shopify_api_url(f'products/{shopify_id}.json')
        response = requests.put(url, json={'product': product_data}, headers=headers)
    else:
        # Create new product
        url = get_shopify_api_url('products.json')
        response = requests.post(url, json={'product': product_data}, headers=headers)
    
    try:
        response.raise_for_status()
        data = response.json()
        return True, data.get('product', {}).get('id'), None
    except requests.exceptions.RequestException as e:
        error_message = str(e)
        try:
            # Try to get detailed error message from response
            error_data = response.json()
            if 'errors' in error_data:
                error_message = f"{error_message} - Details: {error_data['errors']}"
        except:
            pass
        return False, None, error_message


def delete_product_from_shopify(shopify_id):
    """Delete a product from Shopify."""
    url = get_shopify_api_url(f'products/{shopify_id}.json')
    headers = get_shopify_headers()
    
    try:
        response = requests.delete(url, headers=headers)
        response.raise_for_status()
        return True, None
    except requests.exceptions.RequestException as e:
        return False, str(e)


def home(request):
    """Home page - fetch statistics from Shopify in real-time."""
    products = fetch_all_products_from_shopify()
    customers = fetch_all_customers_from_shopify()
    orders = fetch_all_orders_from_shopify()
    
    # Calculate statistics
    active_products = len([p for p in products if p.get('status') == 'active'])
    unfulfilled_orders = len([o for o in orders if o.get('fulfillment_status') == 'unfulfilled'])
    
    context = {
        'product_count': len(products),
        'customer_count': len(customers),
        'order_count': len(orders),
        'active_products': active_products,
        'pending_orders': unfulfilled_orders,
    }
    return render(request, 'shopify_integration/home.html', context)


def product_list(request):
    """Display products fetched directly from Shopify in real-time."""
    # Fetch all products from Shopify
    shopify_products = fetch_all_products_from_shopify()
    
    # Apply search filter
    search_query = request.GET.get('search', '')
    if search_query:
        shopify_products = [
            p for p in shopify_products 
            if search_query.lower() in p.get('title', '').lower() or
               search_query.lower() in p.get('vendor', '').lower() or
               search_query.lower() in p.get('tags', '').lower()
        ]
    
    # Apply status filter
    status_filter = request.GET.get('status', '')
    if status_filter:
        shopify_products = [p for p in shopify_products if p.get('status') == status_filter]
    
    # Apply vendor filter
    vendor_filter = request.GET.get('vendor', '')
    if vendor_filter:
        shopify_products = [p for p in shopify_products if p.get('vendor') == vendor_filter]
    
    # Get unique vendors for filter dropdown
    vendors = list(set([p.get('vendor', '') for p in fetch_all_products_from_shopify() if p.get('vendor')]))
    
    # Convert to template-friendly format
    products = []
    for p in shopify_products:
        variant = p.get('variants', [{}])[0]
        products.append({
            'pk': p.get('id'),  # Add pk for URL reversing
            'id': p.get('id'),
            'shopify_id': p.get('id'),
            'title': p.get('title', ''),
            'status': p.get('status', 'active'),
            'vendor': p.get('vendor', ''),
            'product_type': p.get('product_type', ''),
            'price': variant.get('price', 0),
            'compare_at_price': variant.get('compare_at_price'),
            'sku': variant.get('sku', ''),
            'inventory_quantity': variant.get('inventory_quantity', 0),
            'image_url': p.get('images', [{}])[0].get('src') if p.get('images') else None,
            'tags': p.get('tags', ''),
        })
    
    context = {
        'products': products,
        'search_query': search_query,
        'status_filter': status_filter,
        'vendor_filter': vendor_filter,
        'vendors': vendors,
        'status_choices': [('active', 'Active'), ('draft', 'Draft'), ('archived', 'Archived')],
    }
    
    return render(request, 'shopify_integration/product_list.html', context)


def product_detail(request, pk):
    """View product details fetched from Shopify in real-time."""
    # Fetch product from Shopify
    shopify_product = fetch_product_from_shopify(pk)
    
    if not shopify_product:
        messages.error(request, 'Product not found in Shopify.')
        return redirect('product_list')
    
    variant = shopify_product.get('variants', [{}])[0]
    
    # Convert to template-friendly format
    product = {
        'pk': shopify_product.get('id'),
        'shopify_id': shopify_product.get('id'),
        'title': shopify_product.get('title', ''),
        'description': shopify_product.get('body_html', ''),
        'status': shopify_product.get('status', 'active'),
        'vendor': shopify_product.get('vendor', ''),
        'product_type': shopify_product.get('product_type', ''),
        'price': variant.get('price', 0),
        'compare_at_price': variant.get('compare_at_price'),
        'sku': variant.get('sku', ''),
        'barcode': variant.get('barcode', ''),
        'inventory_quantity': variant.get('inventory_quantity', 0),
        'weight': variant.get('weight'),
        'weight_unit': variant.get('weight_unit', 'kg'),
        'requires_shipping': variant.get('requires_shipping', True),
        'taxable': variant.get('taxable', True),
        'tags': shopify_product.get('tags', ''),
        'image_url': shopify_product.get('images', [{}])[0].get('src') if shopify_product.get('images') else None,
        'created_at': shopify_product.get('created_at'),
        'updated_at': shopify_product.get('updated_at'),
        'published_at': shopify_product.get('published_at'),
    }
    
    # Calculate discount percentage
    if product['compare_at_price'] and float(product['compare_at_price']) > float(product['price']):
        product['is_on_sale'] = True
        product['discount_percentage'] = round(
            ((float(product['compare_at_price']) - float(product['price'])) / float(product['compare_at_price'])) * 100, 2
        )
    else:
        product['is_on_sale'] = False
        product['discount_percentage'] = 0
    
    # Tags list
    product['get_tags_list'] = [tag.strip() for tag in product['tags'].split(',')] if product['tags'] else []
    
    context = {
        'product': product,
        'inventory': None,  # Inventory data comes from Shopify variant
    }
    return render(request, 'shopify_integration/product_detail.html', context)


def product_edit(request, pk):
    """Edit a product - fetch from Shopify and update back to Shopify."""
    # Fetch product from Shopify
    shopify_product = fetch_product_from_shopify(pk)
    
    if not shopify_product:
        messages.error(request, 'Product not found in Shopify.')
        return redirect('product_list')
    
    if request.method == 'POST':
        variant = shopify_product.get('variants', [{}])[0]
        
        # Prepare updated product data
        product_data = {
            'title': request.POST.get('title'),
            'body_html': request.POST.get('description', ''),
            'vendor': request.POST.get('vendor', ''),
            'product_type': request.POST.get('product_type', ''),
            'status': request.POST.get('status', 'draft'),
            'tags': request.POST.get('tags', ''),
        }
        
        # Update variant
        product_data['variants'] = [{
            'id': variant.get('id'),
            'price': str(request.POST.get('price')),
            'sku': request.POST.get('sku', ''),
            'barcode': request.POST.get('barcode', ''),
            'inventory_quantity': int(request.POST.get('inventory_quantity', 0)),
            'weight': float(request.POST.get('weight', 0)) if request.POST.get('weight') else None,
            'weight_unit': request.POST.get('weight_unit', 'kg'),
            'requires_shipping': request.POST.get('requires_shipping') == 'true',
            'taxable': request.POST.get('taxable') == 'true',
        }]
        
        if request.POST.get('compare_at_price'):
            product_data['variants'][0]['compare_at_price'] = str(request.POST.get('compare_at_price'))
        
        # Sync to Shopify
        success, shopify_id, error = sync_product_to_shopify(product_data, pk)
        
        if success:
            messages.success(request, f'Product updated successfully on Shopify!')
            return redirect('product_detail', pk=pk)
        else:
            messages.error(request, f'Failed to update product on Shopify: {error}')
    
    # Convert to template format
    variant = shopify_product.get('variants', [{}])[0]
    product = {
        'pk': shopify_product.get('id'),
        'title': shopify_product.get('title', ''),
        'handle': shopify_product.get('handle', ''),
        'description': shopify_product.get('body_html', ''),
        'vendor': shopify_product.get('vendor', ''),
        'product_type': shopify_product.get('product_type', ''),
        'status': shopify_product.get('status', 'active'),
        'price': variant.get('price', 0),
        'compare_at_price': variant.get('compare_at_price'),
        'cost_per_item': variant.get('cost'),
        'sku': variant.get('sku', ''),
        'barcode': variant.get('barcode', ''),
        'inventory_quantity': variant.get('inventory_quantity', 0),
        'weight': variant.get('weight'),
        'weight_unit': variant.get('weight_unit', 'kg'),
        'requires_shipping': variant.get('requires_shipping', True),
        'taxable': variant.get('taxable', True),
        'tags': shopify_product.get('tags', ''),
    }
    
    return render(request, 'shopify_integration/product_form.html', {
        'product': product,
        'action': 'Edit',
        'status_choices': [('active', 'Active'), ('draft', 'Draft'), ('archived', 'Archived')],
    })


def product_delete(request, pk):
    """Delete a product from Shopify."""
    if request.method == 'POST':
        success, error = delete_product_from_shopify(pk)
        
        if success:
            messages.success(request, f'Product deleted successfully from Shopify!')
        else:
            messages.error(request, f'Failed to delete from Shopify: {error}')
        
        return redirect('product_list')
    
    # Fetch product for confirmation
    shopify_product = fetch_product_from_shopify(pk)
    product = {'pk': pk, 'title': shopify_product.get('title', 'Unknown') if shopify_product else 'Unknown'}
    
    return render(request, 'shopify_integration/product_confirm_delete.html', {'product': product})


def customer_list(request):
    """Display customers fetched directly from Shopify in real-time."""
    # Fetch all customers from Shopify
    shopify_customers = fetch_all_customers_from_shopify()
    
    # Apply search filter
    search_query = request.GET.get('search', '')
    if search_query:
        shopify_customers = [
            c for c in shopify_customers
            if search_query.lower() in c.get('email', '').lower() or
               search_query.lower() in c.get('first_name', '').lower() or
               search_query.lower() in c.get('last_name', '').lower()
        ]
    
    # Convert to template-friendly format
    customers = []
    for c in shopify_customers:
        customers.append({
            'pk': c.get('id'),
            'shopify_id': c.get('id'),
            'email': c.get('email', ''),
            'first_name': c.get('first_name', ''),
            'last_name': c.get('last_name', ''),
            'full_name': f"{c.get('first_name', '')} {c.get('last_name', '')}".strip(),
            'phone': c.get('phone', ''),
            'orders_count': c.get('orders_count', 0),
            'total_spent': c.get('total_spent', 0),
            'state': c.get('state', 'enabled'),
            'verified_email': c.get('verified_email', False),
            'tags': c.get('tags', ''),
            'get_state_display': c.get('state', 'enabled').title(),
        })
    
    context = {
        'customers': customers,
        'search_query': search_query,
    }
    return render(request, 'shopify_integration/customer_list.html', context)


def customer_detail(request, pk):
    """View customer details fetched from Shopify in real-time."""
    # Fetch customer from Shopify
    shopify_customer = fetch_customer_from_shopify(pk)
    
    if not shopify_customer:
        messages.error(request, 'Customer not found in Shopify.')
        return redirect('customer_list')
    
    # Convert to template format
    customer = {
        'pk': shopify_customer.get('id'),
        'shopify_id': shopify_customer.get('id'),
        'email': shopify_customer.get('email', ''),
        'first_name': shopify_customer.get('first_name', ''),
        'last_name': shopify_customer.get('last_name', ''),
        'full_name': f"{shopify_customer.get('first_name', '')} {shopify_customer.get('last_name', '')}".strip(),
        'phone': shopify_customer.get('phone', ''),
        'orders_count': shopify_customer.get('orders_count', 0),
        'total_spent': shopify_customer.get('total_spent', 0),
        'state': shopify_customer.get('state', 'enabled'),
        'get_state_display': shopify_customer.get('state', 'enabled').title(),
        'verified_email': shopify_customer.get('verified_email', False),
        'tax_exempt': shopify_customer.get('tax_exempt', False),
        'notes': shopify_customer.get('note', ''),
        'tags': shopify_customer.get('tags', ''),
        'get_tags_list': [tag.strip() for tag in shopify_customer.get('tags', '').split(',')] if shopify_customer.get('tags') else [],
        'created_at': shopify_customer.get('created_at'),
        'last_order_date': shopify_customer.get('last_order_date'),
    }
    
    # Fetch customer's orders
    all_orders = fetch_all_orders_from_shopify()
    customer_orders = [o for o in all_orders if o.get('customer', {}).get('id') == pk]
    
    orders = []
    for o in customer_orders:
        orders.append({
            'pk': o.get('id'),
            'order_number': o.get('order_number', o.get('id')),
            'created_at': o.get('created_at'),
            'financial_status': o.get('financial_status', 'pending'),
            'get_financial_status_display': o.get('financial_status', 'pending').replace('_', ' ').title(),
            'fulfillment_status': o.get('fulfillment_status'),
            'get_fulfillment_status_display': o.get('fulfillment_status', '').replace('_', ' ').title() if o.get('fulfillment_status') else None,
            'total_price': o.get('total_price', 0),
        })
    
    context = {
        'customer': customer,
        'orders': orders,
    }
    return render(request, 'shopify_integration/customer_detail.html', context)


def order_list(request):
    """Display orders fetched directly from Shopify in real-time."""
    # Fetch all orders from Shopify
    shopify_orders = fetch_all_orders_from_shopify()
    
    # Apply filters
    financial_status = request.GET.get('financial_status', '')
    if financial_status:
        shopify_orders = [o for o in shopify_orders if o.get('financial_status') == financial_status]
    
    fulfillment_status = request.GET.get('fulfillment_status', '')
    if fulfillment_status:
        shopify_orders = [o for o in shopify_orders if o.get('fulfillment_status') == fulfillment_status]
    
    # Convert to template-friendly format
    orders = []
    for o in shopify_orders:
        customer = o.get('customer', {})
        orders.append({
            'pk': o.get('id'),
            'shopify_id': o.get('id'),
            'order_number': o.get('order_number', o.get('id')),
            'customer': {
                'full_name': f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip() if customer else None,
                'pk': customer.get('id') if customer else None,
            } if customer else None,
            'email': o.get('email', ''),
            'created_at': o.get('created_at'),
            'financial_status': o.get('financial_status', 'pending'),
            'get_financial_status_display': o.get('financial_status', 'pending').replace('_', ' ').title(),
            'fulfillment_status': o.get('fulfillment_status'),
            'get_fulfillment_status_display': o.get('fulfillment_status', '').replace('_', ' ').title() if o.get('fulfillment_status') else None,
            'total_price': o.get('total_price', 0),
            'currency': o.get('currency', 'USD'),
        })
    
    context = {
        'orders': orders,
        'financial_status': financial_status,
        'fulfillment_status': fulfillment_status,
        'financial_status_choices': [
            ('pending', 'Pending'),
            ('authorized', 'Authorized'),
            ('partially_paid', 'Partially Paid'),
            ('paid', 'Paid'),
            ('partially_refunded', 'Partially Refunded'),
            ('refunded', 'Refunded'),
            ('voided', 'Voided'),
        ],
        'fulfillment_status_choices': [
            ('fulfilled', 'Fulfilled'),
            ('partial', 'Partial'),
            ('unfulfilled', 'Unfulfilled'),
            ('restocked', 'Restocked'),
        ],
    }
    return render(request, 'shopify_integration/order_list.html', context)


def order_detail(request, pk):
    """View order details fetched from Shopify in real-time."""
    # Fetch order from Shopify
    shopify_order = fetch_order_from_shopify(pk)
    
    if not shopify_order:
        messages.error(request, 'Order not found in Shopify.')
        return redirect('order_list')
    
    # Convert to template format
    customer = shopify_order.get('customer', {})
    order = {
        'pk': shopify_order.get('id'),
        'shopify_id': shopify_order.get('id'),
        'order_number': shopify_order.get('order_number', shopify_order.get('id')),
        'customer': {
            'pk': customer.get('id'),
            'full_name': f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip(),
            'email': customer.get('email', ''),
            'phone': customer.get('phone', ''),
        } if customer else None,
        'email': shopify_order.get('email', ''),
        'created_at': shopify_order.get('created_at'),
        'processed_at': shopify_order.get('processed_at'),
        'financial_status': shopify_order.get('financial_status', 'pending'),
        'get_financial_status_display': shopify_order.get('financial_status', 'pending').replace('_', ' ').title(),
        'fulfillment_status': shopify_order.get('fulfillment_status'),
        'get_fulfillment_status_display': shopify_order.get('fulfillment_status', '').replace('_', ' ').title() if shopify_order.get('fulfillment_status') else None,
        'subtotal_price': shopify_order.get('subtotal_price', 0),
        'total_tax': shopify_order.get('total_tax', 0),
        'total_shipping': shopify_order.get('total_shipping_price_set', {}).get('shop_money', {}).get('amount', 0),
        'total_discounts': shopify_order.get('total_discounts', 0),
        'total_price': shopify_order.get('total_price', 0),
        'currency': shopify_order.get('currency', 'USD'),
        'shipping_address': shopify_order.get('shipping_address'),
        'billing_address': shopify_order.get('billing_address'),
        'note': shopify_order.get('note', ''),
        'tags': shopify_order.get('tags', ''),
    }
    
    # Format addresses
    if order['shipping_address']:
        addr = order['shipping_address']
        order['shipping_address'] = f"{addr.get('name', '')}\n{addr.get('address1', '')}\n{addr.get('address2', '')}\n{addr.get('city', '')}, {addr.get('province', '')} {addr.get('zip', '')}\n{addr.get('country', '')}"
    
    if order['billing_address']:
        addr = order['billing_address']
        order['billing_address'] = f"{addr.get('name', '')}\n{addr.get('address1', '')}\n{addr.get('address2', '')}\n{addr.get('city', '')}, {addr.get('province', '')} {addr.get('zip', '')}\n{addr.get('country', '')}"
    
    # Line items
    items = []
    for line_item in shopify_order.get('line_items', []):
        items.append({
            'title': line_item.get('title', ''),
            'variant_title': line_item.get('variant_title', ''),
            'sku': line_item.get('sku', ''),
            'quantity': line_item.get('quantity', 1),
            'price': line_item.get('price', 0),
            'total_discount': line_item.get('total_discount', 0),
            'line_total': float(line_item.get('price', 0)) * int(line_item.get('quantity', 1)) - float(line_item.get('total_discount', 0)),
            'product': {'pk': line_item.get('product_id')} if line_item.get('product_id') else None,
        })
    
    context = {
        'order': order,
        'items': items,
    }
    return render(request, 'shopify_integration/order_detail.html', context)


# ============================================
# Merchant Views
# ============================================

def merchant_login(request):
    """Merchant login view."""
    if request.user.is_authenticated:
        return redirect('merchant_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('merchant_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'shopify_integration/merchant_login.html')


def merchant_signup(request):
    """Merchant signup view."""
    if request.user.is_authenticated:
        return redirect('merchant_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        business_name = request.POST.get('business_name')
        
        # Validation
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
        else:
            # Create user
            user = User.objects.create_user(username=username, email=email, password=password1)
            
            # Create merchant profile
            try:
                merchant = Merchant.objects.create(
                    user=user,
                    business_name=business_name,
                    email=email
                )
                messages.success(request, 'Account created successfully! Please log in.')
                return redirect('merchant_login')
            except Exception as e:
                user.delete()
                messages.error(request, f'Error creating merchant profile: {str(e)}')
    
    return render(request, 'shopify_integration/merchant_signup.html')


def merchant_logout(request):
    """Merchant logout view."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('merchant_login')


@login_required(login_url='merchant_login')
def merchant_dashboard(request):
    """Merchant dashboard view."""
    # Get merchant profile
    try:
        merchant = Merchant.objects.get(user=request.user)
    except Merchant.DoesNotExist:
        merchant = None
        messages.warning(request, 'Please complete your merchant profile.')
        return render(request, 'shopify_integration/merchant_dashboard.html', {'merchant': None})
    
    # Get merchant's products from local database
    merchant_product_ids = list(merchant.products.values_list('shopify_id', flat=True))
    
    # Fetch all products from Shopify
    all_products = fetch_all_products_from_shopify()
    
    # Filter only products that belong to this merchant
    products = [p for p in all_products if p.get('id') in merchant_product_ids]
    
    # Calculate statistics
    stats = {
        'total_products': len(products),
        'active_products': len([p for p in products if p.get('status') == 'active']),
        'draft_products': len([p for p in products if p.get('status') == 'draft']),
        'total_inventory': sum(p.get('variants', [{}])[0].get('inventory_quantity', 0) for p in products),
    }
    
    # Products by status
    products_by_status = {
        'active': stats['active_products'],
        'draft': stats['draft_products'],
        'archived': len([p for p in products if p.get('status') == 'archived']),
    }
    
    # Recent products (last 10)
    recent_products = []
    for p in products[:10]:
        variant = p.get('variants', [{}])[0]
        recent_products.append({
            'title': p.get('title', ''),
            'status': p.get('status', 'active'),
            'get_status_display': p.get('status', 'active').title(),
            'price': variant.get('price', 0),
            'inventory_quantity': variant.get('inventory_quantity', 0),
            'sku': variant.get('sku', ''),
            'created_at': p.get('created_at'),
        })
    
    context = {
        'merchant': merchant,
        'stats': stats,
        'products_by_status': products_by_status,
        'recent_products': recent_products,
    }
    return render(request, 'shopify_integration/merchant_dashboard.html', context)


@login_required(login_url='merchant_login')
def merchant_add_product(request):
    """Add a new product to Shopify."""
    # Get merchant profile
    try:
        merchant = Merchant.objects.get(user=request.user)
    except Merchant.DoesNotExist:
        messages.error(request, 'Merchant profile not found. Please contact support.')
        return redirect('merchant_dashboard')
    
    if request.method == 'POST':
        # Use constant test data
        product_data = {
            'title': 'Test Product - Sample Item',
            'body_html': '<p>This is a test product with sample data.</p>',
            'vendor': 'Test Vendor',
            'product_type': 'Test Type',
            'status': 'draft',
            'tags': 'test, sample',
            'variants': [{
                'price': '29.99',
                'sku': 'TEST-SKU-001',
                'inventory_quantity': 10,
                'weight': 1.0,
                'weight_unit': 'kg',
            }]
        }
        
        # Handle image uploads
        uploaded_images = request.FILES.getlist('product_images')
        if uploaded_images:
            images_data = []
            for image_file in uploaded_images:
                # Read image and convert to base64
                image_content = image_file.read()
                encoded_image = base64.b64encode(image_content).decode('utf-8')
                
                images_data.append({
                    'attachment': encoded_image,
                    'filename': image_file.name
                })
            
            # Add images to product data
            product_data['images'] = images_data
        
        # Sync to Shopify
        success, shopify_id, error = sync_product_to_shopify(product_data)
        
        if success:
            # Create local Product record with merchant relationship
            try:
                product, created = Product.objects.get_or_create(
                    shopify_id=shopify_id,
                    defaults={'merchant': merchant}
                )
                
                # Save images locally if needed
                if uploaded_images and created:
                    for image_file in request.FILES.getlist('product_images'):
                        ProductImage.objects.create(
                            product=product,
                            image=image_file,
                            alt_text=product_data['title'],
                            is_primary=not ProductImage.objects.filter(product=product).exists()
                        )
                
                messages.success(request, f'Product "{product_data["title"]}" added successfully to Shopify with {len(uploaded_images)} image(s)!' if uploaded_images else f'Product "{product_data["title"]}" added successfully to Shopify!')
                return redirect('merchant_dashboard')
            except Exception as e:
                messages.warning(request, f'Product added to Shopify but failed to link to your account: {str(e)}')
                return redirect('merchant_dashboard')
        else:
            messages.error(request, f'Failed to add product to Shopify: {error}')
    
    context = {
        'action': 'Add',
        'status_choices': [('active', 'Active'), ('draft', 'Draft'), ('archived', 'Archived')],
    }
    return render(request, 'shopify_integration/merchant_add_product.html', context)
