# Django Shopify Integration Project

A Django-based application that integrates with Shopify to manage products, customers, and orders.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- A Shopify store with API access

### Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd "c:\Users\MOHAMED-ABOELLIL\Desktop\New folder\django hh"
   ```

2. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   
   Create a `.env` file in the project root directory with the following:
   ```env
   SHOPIFY_STORE_URL=aboellil-django.myshopify.com
   SHOPIFY_ACCESS_TOKEN=your_access_token_here
   SHOPIFY_API_VERSION=2024-01
   ```

4. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser for Django admin (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Populate sample data (optional)**
   ```bash
   python manage.py populate_sample_data
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

   The application will be available at: `http://127.0.0.1:8000/`

---

## 🔗 Shopify Store Links

### Shopify Admin Dashboard
- **URL**: https://admin.shopify.com/store/aboellil-django
- **Description**: Access your Shopify store admin panel to manage products, orders, and customers directly from Shopify.

### Shopify Storefront
- **URL**: https://aboellil-django.myshopify.com/
- **Password**: `.`
- **Description**: Your public-facing Shopify store where customers can browse and purchase products.

---

## 📄 Django Application Pages

### Django Admin Panel
- **URL**: `http://127.0.0.1:8000/admin/`
- **Description**: Django's built-in admin interface for managing database models, users, and application data.
- **Access**: Requires superuser credentials (created with `python manage.py createsuperuser`)

### Public Pages

#### Home Page
- **URL**: `http://127.0.0.1:8000/`
- **Description**: Main landing page of the application

#### Product Management
- **Product List**: `http://127.0.0.1:8000/products/`
  - View all products synchronized from Shopify in real-time
  
- **Product Detail**: `http://127.0.0.1:8000/products/<id>/`
  - View detailed information about a specific product
  - Example: `http://127.0.0.1:8000/products/1/`
  
- **Edit Product**: `http://127.0.0.1:8000/products/<id>/edit/`
  - Edit product details
  - Example: `http://127.0.0.1:8000/products/1/edit/`
  
- **Delete Product**: `http://127.0.0.1:8000/products/<id>/delete/`
  - Delete a product
  - Example: `http://127.0.0.1:8000/products/1/delete/`

#### Customer Management
- **Customer List**: `http://127.0.0.1:8000/customers/`
  - View all customers synchronized from Shopify in real-time
  
- **Customer Detail**: `http://127.0.0.1:8000/customers/<id>/`
  - View detailed information about a specific customer
  - Example: `http://127.0.0.1:8000/customers/1/`

#### Order Management
- **Order List**: `http://127.0.0.1:8000/orders/`
  - View all orders synchronized from Shopify in real-time
  
- **Order Detail**: `http://127.0.0.1:8000/orders/<id>/`
  - View detailed information about a specific order
  - Example: `http://127.0.0.1:8000/orders/1/`

### Merchant Dashboard (Authentication Required)

#### Authentication Pages
- **Merchant Login**: `http://127.0.0.1:8000/merchant/login/`
  - Login page for merchant users
  
- **Merchant Signup**: `http://127.0.0.1:8000/merchant/signup/`
  - Registration page for new merchant accounts
  
- **Merchant Logout**: `http://127.0.0.1:8000/merchant/logout/`
  - Logout endpoint (redirects to login page)

#### Merchant Features
- **Merchant Dashboard**: `http://127.0.0.1:8000/merchant/`
  - Main dashboard for logged-in merchants
  - Overview of products, orders, and store statistics
  
- **Add Product**: `http://127.0.0.1:8000/merchant/add-product/`
  - Form to add new products to your Shopify store
  - Accessible only to authenticated merchants

---

## 🛠️ Management Commands

### Sync Shopify Data
```bash
python manage.py sync_shopify
```
Synchronizes products, customers, and orders from your Shopify store to the local database.

### Populate Sample Data
```bash
python manage.py populate_sample_data
```
Populates the database with sample data for testing purposes.

---

## 📂 Project Structure

```
django hh/
├── db.sqlite3                      # SQLite database
├── manage.py                       # Django management script
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── media/                          # Media files (product images)
│   └── product_images/
├── my_shopify_app/                 # Main project configuration
│   ├── settings.py                 # Django settings
│   ├── urls.py                     # Main URL configuration
│   └── wsgi.py                     # WSGI configuration
└── shopify_integration/            # Shopify integration app
    ├── models.py                   # Database models
    ├── views.py                    # View functions
    ├── urls.py                     # App URL configuration
    ├── admin.py                    # Admin configuration
    ├── management/commands/        # Custom management commands
    └── templates/                  # HTML templates
```

---

## 🔧 Configuration

### Environment Variables

The application uses the following environment variables (configure in `.env` file):

- `SHOPIFY_STORE_URL`: Your Shopify store URL (e.g., `aboellil-django.myshopify.com`)
- `SHOPIFY_ACCESS_TOKEN`: Your Shopify Admin API access token
- `SHOPIFY_API_VERSION`: Shopify API version (default: `2024-01`)

### Database

The project uses SQLite by default (`db.sqlite3`). For production, consider using PostgreSQL or MySQL.

---

## 📝 Notes

- All product, customer, and order data is fetched in **real-time** from Shopify
- The application requires valid Shopify API credentials to function properly
- Media files (product images) are stored in the `media/product_images/` directory
- The merchant dashboard requires user authentication
- Default Django admin is available for advanced database management

---

## 🐛 Troubleshooting

### Server won't start
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 8000 is available or use a different port: `python manage.py runserver 8080`

### Shopify API errors
- Verify your `.env` file contains correct Shopify credentials
- Check that your Shopify access token has the required permissions
- Ensure your Shopify API version is up to date

### Missing data
- Run the sync command: `python manage.py sync_shopify`
- Check your Shopify store has products/customers/orders

---

## 📧 Support

For issues or questions about this project, please check the Shopify API documentation or Django documentation:
- [Shopify API Documentation](https://shopify.dev/docs)
- [Django Documentation](https://docs.djangoproject.com/)

---

## 📄 License

This project is for educational/development purposes.
