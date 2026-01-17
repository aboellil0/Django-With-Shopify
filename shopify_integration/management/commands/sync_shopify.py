"""
Management command to sync data from Shopify to local database.
"""
from django.core.management.base import BaseCommand
from shopify_integration.views import (
    fetch_all_products_from_shopify,
    fetch_all_customers_from_shopify,
    fetch_all_orders_from_shopify
)
from shopify_integration.models import Product, Customer, Order


class Command(BaseCommand):
    help = 'Sync all products, customers, and orders from Shopify to local database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--products',
            action='store_true',
            help='Sync only products',
        )
        parser.add_argument(
            '--customers',
            action='store_true',
            help='Sync only customers',
        )
        parser.add_argument(
            '--orders',
            action='store_true',
            help='Sync only orders',
        )

    def handle(self, *args, **options):
        sync_all = not (options['products'] or options['customers'] or options['orders'])
        
        if sync_all or options['products']:
            self.stdout.write('Syncing products from Shopify...')
            try:
                shopify_products = fetch_all_products_from_shopify()
                synced = 0
                for product_data in shopify_products:
                    shopify_id = product_data.get('id')
                    if shopify_id:
                        Product.objects.get_or_create(shopify_id=shopify_id)
                        synced += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Synced {synced} products from Shopify!'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Error syncing products: {str(e)}'))
        
        if sync_all or options['customers']:
            self.stdout.write('Syncing customers from Shopify...')
            try:
                shopify_customers = fetch_all_customers_from_shopify()
                synced = 0
                for customer_data in shopify_customers:
                    shopify_id = customer_data.get('id')
                    if shopify_id:
                        Customer.objects.get_or_create(shopify_id=shopify_id)
                        synced += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Synced {synced} customers from Shopify!'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Error syncing customers: {str(e)}'))
        
        if sync_all or options['orders']:
            self.stdout.write('Syncing orders from Shopify...')
            try:
                shopify_orders = fetch_all_orders_from_shopify()
                synced = 0
                for order_data in shopify_orders:
                    shopify_id = order_data.get('id')
                    if shopify_id:
                        Order.objects.get_or_create(shopify_id=shopify_id)
                        synced += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Synced {synced} orders from Shopify!'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Error syncing orders: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS('\n=== Sync Complete ==='))
        self.stdout.write(f'Total Products in DB: {Product.objects.count()}')
        self.stdout.write(f'Total Customers in DB: {Customer.objects.count()}')
        self.stdout.write(f'Total Orders in DB: {Order.objects.count()}')
