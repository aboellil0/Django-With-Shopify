from django.core.management.base import BaseCommand
from django.utils import timezone
from shopify_integration.models import Customer, Product, Order, OrderItem, Inventory
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Populate database with sample data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Starting data population...'))
        
        # Clear existing data
        self.stdout.write('Clearing existing data...')
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Inventory.objects.all().delete()
        Product.objects.all().delete()
        Customer.objects.all().delete()
        
        # Create Customers
        self.stdout.write('Creating customers...')
        customers = []
        customer_data = [
            {'first_name': 'John', 'last_name': 'Doe', 'email': 'john.doe@example.com', 'phone': '+1234567890'},
            {'first_name': 'Jane', 'last_name': 'Smith', 'email': 'jane.smith@example.com', 'phone': '+1234567891'},
            {'first_name': 'Bob', 'last_name': 'Johnson', 'email': 'bob.johnson@example.com', 'phone': '+1234567892'},
            {'first_name': 'Alice', 'last_name': 'Williams', 'email': 'alice.williams@example.com', 'phone': '+1234567893'},
            {'first_name': 'Charlie', 'last_name': 'Brown', 'email': 'charlie.brown@example.com', 'phone': '+1234567894'},
            {'first_name': 'Diana', 'last_name': 'Miller', 'email': 'diana.miller@example.com', 'phone': '+1234567895'},
            {'first_name': 'Eve', 'last_name': 'Davis', 'email': 'eve.davis@example.com', 'phone': '+1234567896'},
            {'first_name': 'Frank', 'last_name': 'Garcia', 'email': 'frank.garcia@example.com', 'phone': '+1234567897'},
        ]
        
        for data in customer_data:
            customer = Customer.objects.create(
                **data,
                state=random.choice(['enabled', 'disabled', 'invited']),
                verified_email=random.choice([True, False]),
                tax_exempt=random.choice([True, False]),
                total_spent=Decimal(random.uniform(100, 5000)),
                orders_count=random.randint(1, 20),
                tags='vip,loyal,repeat-customer',
                notes='Sample customer created for testing'
            )
            customers.append(customer)
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(customers)} customers'))
        
        # Create Products
        self.stdout.write('Creating products...')
        products = []
        product_data = [
            {'title': 'Wireless Bluetooth Headphones', 'vendor': 'TechGear', 'type': 'Electronics', 'price': 89.99},
            {'title': 'Smart Fitness Watch', 'vendor': 'FitTech', 'type': 'Wearables', 'price': 199.99},
            {'title': 'Laptop Stand Aluminum', 'vendor': 'OfficeMax', 'type': 'Office', 'price': 49.99},
            {'title': 'USB-C Charging Cable', 'vendor': 'TechGear', 'type': 'Accessories', 'price': 14.99},
            {'title': 'Ergonomic Mouse Pad', 'vendor': 'OfficeMax', 'type': 'Office', 'price': 24.99},
            {'title': '4K Webcam', 'vendor': 'TechGear', 'type': 'Electronics', 'price': 129.99},
            {'title': 'Mechanical Keyboard RGB', 'vendor': 'GameTech', 'type': 'Gaming', 'price': 149.99},
            {'title': 'Portable Phone Charger', 'vendor': 'PowerPlus', 'type': 'Accessories', 'price': 39.99},
            {'title': 'Desk Organizer Set', 'vendor': 'OfficeMax', 'type': 'Office', 'price': 34.99},
            {'title': 'LED Desk Lamp', 'vendor': 'LightPro', 'type': 'Lighting', 'price': 59.99},
            {'title': 'Wireless Gaming Mouse', 'vendor': 'GameTech', 'type': 'Gaming', 'price': 79.99},
            {'title': 'Noise Cancelling Earbuds', 'vendor': 'TechGear', 'type': 'Electronics', 'price': 159.99},
            {'title': 'Laptop Backpack', 'vendor': 'TravelGear', 'type': 'Bags', 'price': 69.99},
            {'title': 'Phone Stand Adjustable', 'vendor': 'OfficeMax', 'type': 'Accessories', 'price': 19.99},
            {'title': 'Bluetooth Speaker Portable', 'vendor': 'AudioMax', 'type': 'Electronics', 'price': 89.99},
        ]
        
        for i, data in enumerate(product_data):
            price = Decimal(str(data['price']))
            compare_price = price + Decimal(random.uniform(10, 50)) if random.choice([True, False]) else None
            
            product = Product.objects.create(
                title=data['title'],
                handle=data['title'].lower().replace(' ', '-'),
                description=f"High-quality {data['title'].lower()} perfect for everyday use. Features include durability, comfort, and modern design.",
                vendor=data['vendor'],
                product_type=data['type'],
                status=random.choice(['active', 'active', 'active', 'draft']),
                price=price,
                compare_at_price=compare_price,
                cost_per_item=price * Decimal('0.6'),
                sku=f'SKU-{1000 + i}',
                barcode=f'{random.randint(100000000000, 999999999999)}',
                inventory_quantity=random.randint(0, 100),
                weight=Decimal(random.uniform(0.1, 5.0)),
                requires_shipping=True,
                taxable=True,
                tags=f'{data["type"].lower()},featured,bestseller',
                published_at=timezone.now() if random.choice([True, False]) else None
            )
            products.append(product)
            
            # Create inventory for each product
            Inventory.objects.create(
                product=product,
                quantity=product.inventory_quantity,
                reserved_quantity=random.randint(0, min(5, product.inventory_quantity)),
                reorder_point=random.randint(5, 15),
                reorder_quantity=random.randint(20, 100),
                location=random.choice(['Warehouse A', 'Warehouse B', 'Store Front', 'Distribution Center']),
                last_restock_date=timezone.now() - timezone.timedelta(days=random.randint(1, 60)),
                last_restock_quantity=random.randint(20, 100),
                notes='Auto-generated inventory record'
            )
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(products)} products with inventory'))
        
        # Create Orders
        self.stdout.write('Creating orders...')
        orders = []
        for i in range(25):
            customer = random.choice(customers)
            order = Order.objects.create(
                order_number=f'ORD-{10000 + i}',
                customer=customer,
                email=customer.email,
                financial_status=random.choice(['pending', 'paid', 'paid', 'paid', 'authorized']),
                fulfillment_status=random.choice(['fulfilled', 'unfulfilled', 'partial']),
                subtotal_price=Decimal('0.00'),
                total_tax=Decimal('0.00'),
                total_discounts=Decimal('0.00'),
                total_shipping=Decimal('10.00'),
                total_price=Decimal('0.00'),
                currency='USD',
                shipping_address=f'{random.randint(100, 999)} Main St, City, State {random.randint(10000, 99999)}',
                billing_address=f'{random.randint(100, 999)} Main St, City, State {random.randint(10000, 99999)}',
                note=f'Sample order #{i+1} for testing',
                tags='test,sample,demo',
                processed_at=timezone.now() - timezone.timedelta(days=random.randint(0, 30))
            )
            
            # Add 1-5 items to each order
            order_subtotal = Decimal('0.00')
            num_items = random.randint(1, 5)
            selected_products = random.sample(products, min(num_items, len(products)))
            
            for product in selected_products:
                quantity = random.randint(1, 3)
                discount = Decimal(random.uniform(0, 10))
                
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    title=product.title,
                    variant_title=random.choice(['Small', 'Medium', 'Large', 'Blue', 'Red', None]),
                    sku=product.sku,
                    quantity=quantity,
                    price=product.price,
                    total_discount=discount,
                    fulfillment_status=order.fulfillment_status,
                    requires_shipping=True,
                    taxable=True
                )
                
                order_subtotal += (product.price * quantity) - discount
            
            # Calculate final order totals
            order.subtotal_price = order_subtotal
            order.total_tax = order_subtotal * Decimal('0.08')  # 8% tax
            order.total_price = order_subtotal + order.total_tax + order.total_shipping - order.total_discounts
            order.save()
            
            orders.append(order)
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(orders)} orders with items'))
        
        # Print summary
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('DATA POPULATION COMPLETE!'))
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(f'Total Customers: {Customer.objects.count()}')
        self.stdout.write(f'Total Products: {Product.objects.count()}')
        self.stdout.write(f'Total Orders: {Order.objects.count()}')
        self.stdout.write(f'Total Order Items: {OrderItem.objects.count()}')
        self.stdout.write(f'Total Inventory Records: {Inventory.objects.count()}')
        self.stdout.write(self.style.SUCCESS('\nYou can now:'))
        self.stdout.write('  1. Access Django Admin at /admin/')
        self.stdout.write('  2. View the dashboard at /dashboard/')
        self.stdout.write('  3. Browse products at /products/')
        self.stdout.write('  4. Browse customers at /customers/')
        self.stdout.write('  5. Browse orders at /orders/')
        self.stdout.write(self.style.SUCCESS('='*50))
