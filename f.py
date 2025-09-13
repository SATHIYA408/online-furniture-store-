import streamlit as st
import pymysql
import pandas as pd
import plotly.express as px
from datetime import datetime
from streamlit_option_menu import option_menu
import hashlib
import os
from io import BytesIO
import requests
from PIL import ImageFont
from PIL import Image
import base64

# ============================================
# 🚀 Configuration & Setup
# ============================================
st.set_page_config(
    page_title="Luxury Furniture Haven",
    page_icon="🛋️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 🔐 Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'furniture_store',
    'cursorclass': pymysql.cursors.DictCursor
}

# 🖼️ Image Configuration
IMAGE_DIR = "images"  # Directory where your images are stored
DEFAULT_IMAGE_URL = "https://via.placeholder.com/300x200?text=No+Image"  # A simple placeholder image
DEFAULT_IMAGE = DEFAULT_IMAGE_URL  # Use the URL instead of a local file

# Create images directory if not exists
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

# 🎨 Custom CSS for Modern Design
def set_custom_style():
    st.markdown("""
    <style>
        .stApp {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            font-family: 'Arial', sans-serif;
        }
        .sidebar .sidebar-content {
            background: linear-gradient(180deg, #4b6cb7 0%, #182848 100%);
            color: white;
        }
        .product-card {
            border-radius: 12px;
            padding: 15px;
            background: white;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            transition: transform 0.3s, box-shadow 0.3s;
            height: 100%;
        }
        .product-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }
        .price-tag {
            color: #ff4b4b;
            font-weight: bold;
            font-size: 1.3em;
        }
        .discount-badge {
            background: #ff4b4b;
            color: white;
            padding: 3px 10px;
            border-radius: 15px;
            font-size: 0.9em;
        }
        .stButton>button {
            border-radius: 8px;
            border: 2px solid #4b6cb7;
            color: white;
            background: #4b6cb7;
            transition: all 0.3s;
        }
        .stButton>button:hover {
            background: white;
            color: #4b6cb7;
            border: 2px solid #4b6cb7;
        }
        .hero-section {
            height: 400px;
            background-size: cover;
            background-position: center;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            text-align: center;
            margin-bottom: 30px;
        }
        @keyframes float {
            0% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
            100% { transform: translateY(0px); }
        }
        .emoji-float {
            animation: float 3s ease-in-out infinite;
            display: inline-block;
        }
        @keyframes gradient {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .hero-animation {
            background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
            background-size: 400% 400%;
            animation: gradient 15s ease infinite;
        }
        .scroll-button:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.2);
        }
        .feature-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 30px rgba(0,0,0,0.1);
        }
    </style>
    """, unsafe_allow_html=True)

# 🔄 Initialize Session State
if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'user' not in st.session_state:
    st.session_state.user = None
if 'view_product_id' not in st.session_state:
    st.session_state.view_product_id = None
if 'checkout' not in st.session_state:
    st.session_state.checkout = False

# ============================================
# 🖼️ Product Image Configuration
# ============================================
PRODUCT_IMAGES = {
    'sofas': {
        'luxury_leather': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc',
        'modern_fabric': 'https://images.unsplash.com/photo-1583845112203-454c6bc86192',
        'sectional': 'https://images.unsplash.com/photo-1600607688969-a5bfa64670e4'
    },
    'beds': {
        'king_wooden': 'https://images.unsplash.com/photo-1505693416388-ac5ce068fe85',
        'queen_upholstered': 'https://images.unsplash.com/photo-1566669437689-aa5f1481f720',
        'platform': 'https://images.unsplash.com/photo-1617325247661-675ab4b64ae2'
    },
    'tables': {
        'dining_set': 'https://images.unsplash.com/photo-1567538096630-e0c55bd6374c',
        'coffee': 'https://images.unsplash.com/photo-1592078615290-033ee584e267',
        'study': 'https://images.unsplash.com/photo-1598300042247-d088f8ab3a91'
    },
    'chairs': {
        'office': 'https://images.unsplash.com/photo-1592078615290-033ee584e267',
        'dining': 'https://images.unsplash.com/photo-1598300042247-d088f8ab3a91',
        'accent': 'https://images.unsplash.com/photo-1567538096631-e71a4d50f921'
    },
    'wardrobes': {
        'walkin': 'https://images.unsplash.com/photo-1600121848594-d8644e57abab',
        'sliding': 'https://images.unsplash.com/photo-1600585152220-90363fe7e115',
        'chest': 'https://images.unsplash.com/photo-1600566752227-513c6ffd8b84'
    }
}

# ============================================
# 🛠️ Database Functions
# ============================================
def get_connection():
    return pymysql.connect(**DB_CONFIG)

def hash_password(password):
    """Secure password hashing with SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def initialize_database():
    """Initialize database with sample data"""
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='root',
        cursorclass=pymysql.cursors.DictCursor
    )
    
    try:
        with connection.cursor() as cursor:
            # Create database and select it
            cursor.execute("CREATE DATABASE IF NOT EXISTS furniture_store")
            cursor.execute("USE furniture_store")
            
            # Create tables in proper dependency order
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                full_name VARCHAR(100),
                address TEXT,
                phone VARCHAR(20),
                is_admin BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                category_id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50) NOT NULL,
                description TEXT,
                image_url VARCHAR(255)
            )
            """)
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                price DECIMAL(10, 2) NOT NULL,
                stock_quantity INT NOT NULL,
                category_id INT,
                material VARCHAR(50),
                dimensions VARCHAR(50),
                color VARCHAR(30),
                weight DECIMAL(10, 2),
                is_featured BOOLEAN DEFAULT FALSE,
                discount DECIMAL(5, 2) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                image_url VARCHAR(255),
                FOREIGN KEY (category_id) REFERENCES categories(category_id)
            )
            """)
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount DECIMAL(10, 2) NOT NULL,
                status VARCHAR(20) DEFAULT 'Pending',
                shipping_address TEXT,
                payment_method VARCHAR(50),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
            """)
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                order_item_id INT AUTO_INCREMENT PRIMARY KEY,
                order_id INT,
                product_id INT,
                quantity INT NOT NULL,
                unit_price DECIMAL(10, 2) NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
            """)
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS cart (
                cart_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                product_id INT,
                quantity INT NOT NULL,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
            """)
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                review_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                product_id INT,
                rating INT NOT NULL,
                comment TEXT,
                review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
            """)
            
            # Check if database is empty - simplified version
            cursor.execute("SELECT COUNT(*) as count FROM products")
            if cursor.fetchone()['count'] == 0:
                st.info("Initializing database with sample data...")
                
                # Create admin user (only once)
                cursor.execute("SELECT COUNT(*) as count FROM users")
                if cursor.fetchone()['count'] == 0:
                    cursor.execute("""
                    INSERT INTO users (username, password, email, full_name, is_admin)
                    VALUES ('admin', %s, 'admin@furniture.com', 'Admin User', TRUE)
                    """, (hash_password('admin123'),))
                
                # Insert categories
                categories = [
                    ('Sofas', 'Luxury seating for your living room', PRODUCT_IMAGES['sofas']['luxury_leather']),
                    ('Beds', 'Premium beds for ultimate comfort', PRODUCT_IMAGES['beds']['king_wooden']),
                    ('Tables', 'Elegant dining & coffee tables', PRODUCT_IMAGES['tables']['dining_set']),
                    ('Chairs', 'Stylish chairs for every space', PRODUCT_IMAGES['chairs']['office']),
                    ('Wardrobes', 'Spacious storage solutions', PRODUCT_IMAGES['wardrobes']['walkin'])
                ]
                
                for cat in categories:
                    cursor.execute("""
                    INSERT INTO categories (name, description, image_url)
                    VALUES (%s, %s, %s)
                    """, cat)
                
                # Get category IDs
                cursor.execute("SELECT name, category_id FROM categories")
                category_map = {row['name']: row['category_id'] for row in cursor.fetchall()}
                
                # Insert products
                products = [
                    # Sofas
                    ('Luxury Leather Sofa', 'Handcrafted Italian leather sofa', 89999.99, 10, 
                     category_map['Sofas'], 'Italian Leather', '84"W x 38"D x 34"H', 
                     'Chestnut Brown', 120, 10, PRODUCT_IMAGES['sofas']['luxury_leather']),
                                        ('Modern Fabric Sofa', 'Contemporary design with premium fabric upholstery', 45999.50, 15,
                     category_map['Sofas'], 'Polyester Blend', '72"W x 35"D x 32"H',
                     'Navy Blue', 85, 5, PRODUCT_IMAGES['sofas']['modern_fabric']),
                    ('Sectional Sofa', 'Spacious L-shaped sectional with chaise lounge', 129999.00, 8,
                     category_map['Sofas'], 'Microfiber', '120"W x 80"D x 34"H',
                     'Charcoal Gray', 180, 15, PRODUCT_IMAGES['sofas']['sectional']),
                    
                    # Beds
                    ('King Size Wooden Bed', 'Solid teak wood king size bed with storage', 75999.00, 12,
                     category_map['Beds'], 'Teak Wood', '78"W x 84"L x 42"H',
                     'Natural Wood', 150, 0, PRODUCT_IMAGES['beds']['king_wooden']),
                    ('Queen Size Upholstered Bed', 'Luxurious padded headboard with LED lighting', 65999.00, 10,
                     category_map['Beds'], 'Fabric', '64"W x 80"L x 48"H',
                     'Ivory White', 120, 10, PRODUCT_IMAGES['beds']['queen_upholstered']),
                    ('Modern Platform Bed', 'Sleek low-profile design with minimalist aesthetics', 49999.00, 18,
                     category_map['Beds'], 'Engineered Wood', '60"W x 80"L x 18"H',
                     'Walnut Finish', 90, 0, PRODUCT_IMAGES['beds']['platform']),
                    
                    # Tables
                    ('Dining Table Set', '6-seater dining table with matching chairs', 42999.00, 5,
                     category_map['Tables'], 'Solid Oak', '72"L x 40"W x 30"H',
                     'Dark Oak', 80, 20, PRODUCT_IMAGES['tables']['dining_set']),
                    ('Coffee Table', 'Modern glass top coffee table with metal frame', 18999.00, 15,
                     category_map['Tables'], 'Glass/Metal', '48"L x 24"W x 18"H',
                     'Chrome/Glass', 35, 5, PRODUCT_IMAGES['tables']['coffee']),
                    ('Study Table', 'Ergonomic study/work desk with cable management', 15999.00, 20,
                     category_map['Tables'], 'Engineered Wood', '48"W x 24"D x 30"H',
                     'White', 25, 0, PRODUCT_IMAGES['tables']['study']),
                    
                    # Chairs
                    ('Executive Office Chair', 'Premium ergonomic office chair with lumbar support', 12999.00, 25,
                     category_map['Chairs'], 'Leather/Metal', '26"W x 26"D x 42"H',
                     'Black', 35, 10, PRODUCT_IMAGES['chairs']['office']),
                    ('Dining Chair (Set of 2)', 'Elegant upholstered dining chairs with wooden legs', 8999.00, 30,
                     category_map['Chairs'], 'Fabric/Wood', '20"W x 22"D x 38"H',
                     'Beige', 15, 0, PRODUCT_IMAGES['chairs']['dining']),
                    ('Accent Chair', 'Modern stylish lounge chair with velvet upholstery', 14999.00, 18,
                     category_map['Chairs'], 'Velvet/Metal', '28"W x 32"D x 32"H',
                     'Emerald Green', 22, 15, PRODUCT_IMAGES['chairs']['accent']),
                    
                    # Wardrobes
                    ('Walk-in Wardrobe', 'Spacious 6-door wardrobe with mirror panels', 89999.00, 6,
                     category_map['Wardrobes'], 'Engineered Wood', '96"W x 24"D x 84"H',
                     'Glossy White', 200, 25, PRODUCT_IMAGES['wardrobes']['walkin']),
                    ('Sliding Door Wardrobe', 'Modern 4-door sliding wardrobe with LED lighting', 65999.00, 8,
                     category_map['Wardrobes'], 'MDF', '72"W x 24"D x 84"H',
                     'Walnut Finish', 150, 10, PRODUCT_IMAGES['wardrobes']['sliding']),
                    ('Chest of Drawers', '5-drawer storage unit with soft-close mechanism', 22999.00, 12,
                     category_map['Wardrobes'], 'Solid Wood', '36"W x 18"D x 48"H',
                     'Oak Finish', 60, 0, PRODUCT_IMAGES['wardrobes']['chest'])
                
                ]
                
                for prod in products:
                    try:
                        cursor.execute("""
                        INSERT INTO products (name, description, price, stock_quantity, category_id,
                        material, dimensions, color, weight, discount, image_url)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """, prod)
                    except Exception as e:
                        st.error(f"Error inserting product {prod[0]}: {str(e)}")
                        continue
                
                # Mark some products as featured
                cursor.execute("""
                UPDATE products SET is_featured = TRUE 
                WHERE product_id IN (1, 4, 7, 10, 13)
                """)
                
                connection.commit()
                st.success("Database initialized successfully!")
                
    except Exception as e:
        connection.rollback()
        st.error(f"Error initializing database: {str(e)}")
        raise
    finally:
        connection.close()

def get_categories():
    """Get all product categories"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM categories")
            return cursor.fetchall()
    finally:
        connection.close()

def get_products(category=None, min_price=0, max_price=1000000, sort_by="Featured"):
    """Get products with filters"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            query = """
            SELECT p.*, c.name as category_name
            FROM products p
            JOIN categories c ON p.category_id = c.category_id
            WHERE p.price BETWEEN %s AND %s
            """
            params = [min_price, max_price]
            
            if category:
                query += " AND p.category_id = (SELECT category_id FROM categories WHERE name = %s)"
                params.append(category)
            
            if sort_by == "Featured":
                query += " ORDER BY p.is_featured DESC, p.created_at DESC"
            elif sort_by == "Price: Low to High":
                query += " ORDER BY p.price ASC"
            elif sort_by == "Price: High to Low":
                query += " ORDER BY p.price DESC"
            elif sort_by == "Newest":
                query += " ORDER BY p.created_at DESC"
            
            # DEBUG: Print the query and parameters
            print(f"Executing query: {query}")
            print(f"With parameters: {params}")
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            # DEBUG: Print number of results
            print(f"Found {len(results)} products")
            
            return results
    finally:
        connection.close()

def get_product_details(product_id):
    """Get full details for a single product"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
            SELECT p.*, c.name as category_name
            FROM products p
            JOIN categories c ON p.category_id = c.category_id
            WHERE p.product_id = %s
            """, (product_id,))
            product = cursor.fetchone()
            
            if product:
                cursor.execute("""
                SELECT r.*, u.username, u.full_name
                FROM reviews r
                JOIN users u ON r.user_id = u.user_id
                WHERE r.product_id = %s
                ORDER BY r.review_date DESC
                """, (product_id,))
                product['reviews'] = cursor.fetchall()
                
                if product['reviews']:
                    product['avg_rating'] = sum(review['rating'] for review in product['reviews']) / len(product['reviews'])
                else:
                    product['avg_rating'] = 0
                
            return product
    finally:
        connection.close()

def authenticate(username, password):
    """Authenticate user"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                (username, hash_password(password))
            )
            return cursor.fetchone()
    finally:
        connection.close()

def register_user(username, password, email, full_name=None):
    """Register new user"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO users (username, password, email, full_name) VALUES (%s, %s, %s, %s)",
                (username, hash_password(password), email, full_name)
            )
        connection.commit()
        return True
    except pymysql.err.IntegrityError:
        return False
    finally:
        connection.close()

def create_order(user_id, items, shipping_address, payment_method):
    """Create new order"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            total_amount = sum(item['price'] * item['quantity'] for item in items)
            
            cursor.execute("""
            INSERT INTO orders (user_id, total_amount, shipping_address, payment_method)
            VALUES (%s, %s, %s, %s)
            """, (user_id, total_amount, shipping_address, payment_method))
            order_id = cursor.lastrowid
            
            for item in items:
                cursor.execute("""
                INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
                """, (order_id, item['product_id'], item['quantity'], item['price']))
                
                cursor.execute("""
                UPDATE products 
                SET stock_quantity = stock_quantity - %s
                WHERE product_id = %s
                """, (item['quantity'], item['product_id']))
            
            connection.commit()
            return order_id
    except Exception as e:
        connection.rollback()
        raise e
    finally:
        connection.close()

def get_user_orders(user_id):
    """Get orders for a user"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
            SELECT o.*, 
                   (SELECT COUNT(*) FROM order_items WHERE order_id = o.order_id) as item_count
            FROM orders o
            WHERE o.user_id = %s
            ORDER BY o.order_date DESC
            """, (user_id,))
            return cursor.fetchall()
    finally:
        connection.close()

def get_order_details(order_id):
    """Get details for a specific order"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM orders WHERE order_id = %s", (order_id,))
            order = cursor.fetchone()
            
            if order:
                cursor.execute("""
                SELECT oi.*, p.name, p.image_path
                FROM order_items oi
                JOIN products p ON oi.product_id = p.product_id
                WHERE oi.order_id = %s
                """, (order_id,))
                order['items'] = cursor.fetchall()
            
            return order
    finally:
        connection.close()

def add_review(product_id, user_id, rating, comment):
    """Add product review"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
            INSERT INTO reviews (product_id, user_id, rating, comment)
            VALUES (%s, %s, %s, %s)
            """, (product_id, user_id, rating, comment))
        connection.commit()
    finally:
        connection.close()

def update_user_info(user_id, email, full_name, address, phone):
    """Update user profile"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
            UPDATE users
            SET email = %s, full_name = %s, address = %s, phone = %s
            WHERE user_id = %s
            """, (email, full_name, address, phone, user_id))
        connection.commit()
        
        # Update session state
        st.session_state.user.update({
            'email': email,
            'full_name': full_name,
            'address': address,
            'phone': phone
        })
    finally:
        connection.close()

def get_sales_data():
    """Get sales analytics for admin dashboard"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT SUM(total_amount) as total_revenue FROM orders")
            total_revenue = cursor.fetchone()['total_revenue'] or 0
            
            cursor.execute("SELECT COUNT(*) as total_orders FROM orders")
            total_orders = cursor.fetchone()['total_orders']
            
            avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
            
            cursor.execute("SELECT COUNT(*) as active_products FROM products WHERE stock_quantity > 0")
            active_products = cursor.fetchone()['active_products']
            
            cursor.execute("""
            SELECT DATE(order_date) as date, SUM(total_amount) as amount
            FROM orders
            GROUP BY DATE(order_date)
            ORDER BY DATE(order_date)
            """)
            daily_sales = cursor.fetchall()
            
            cursor.execute("""
            SELECT c.name as category, SUM(oi.unit_price * oi.quantity) as sales
            FROM order_items oi
            JOIN products p ON oi.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            GROUP BY c.name
            """)
            sales_by_category = cursor.fetchall()
            
            return {
                'total_revenue': total_revenue,
                'total_orders': total_orders,
                'avg_order_value': avg_order_value,
                'active_products': active_products,
                'daily_sales': daily_sales,
                'sales_by_category': sales_by_category
            }
    finally:
        connection.close()

def get_recent_orders(limit=5):
    """Get recent orders for admin dashboard"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
            SELECT o.*, u.username, 
                   (SELECT COUNT(*) FROM order_items WHERE order_id = o.order_id) as item_count
            FROM orders o
            JOIN users u ON o.user_id = u.user_id
            ORDER BY o.order_date DESC
            LIMIT %s
            """, (limit,))
            return cursor.fetchall()
    finally:
        connection.close()

def get_product_stats():
    """Get product performance stats"""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
            SELECT p.product_id, p.name, p.price, p.stock_quantity,
                   COUNT(oi.order_item_id) as units_sold,
                   SUM(oi.unit_price * oi.quantity) as revenue
            FROM products p
            LEFT JOIN order_items oi ON p.product_id = oi.product_id
            GROUP BY p.product_id
            ORDER BY revenue DESC
            """)
            return cursor.fetchall()
    finally:
        connection.close()

# ============================================
# 🎨 UI Components
# ============================================
def display_image(image_url, product_name="Product"):
    """Displays the image from URL with fallback"""
    try:
        if image_url and image_url.startswith(('http://', 'https://')):
            response = requests.get(image_url)
            if response.status_code == 200:
                return Image.open(BytesIO(response.content))
        
        # Fallback to placeholder
        response = requests.get(DEFAULT_IMAGE_URL)
        return Image.open(BytesIO(response.content))
    except Exception as e:
        print(f"Error loading image: {e}")
        return Image.new("RGB", (300, 200), "lightgray")

def verify_image_path(image_path):
    """Verify if image exists or return default"""
    if image_path and os.path.exists(image_path):
        return image_path
    return DEFAULT_IMAGE

def login_form():
    with st.form("Login Form"):
        st.subheader("🔑 Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            if not username or not password:
                st.error("Please enter both username and password")
                return
            
            user = authenticate(username, password)
            if user:
                st.session_state.user = {
                    'user_id': user['user_id'],
                    'username': user['username'],
                    'email': user['email'],
                    'is_admin': user['is_admin']
                }
                st.success(f"Welcome back, {user['username']}!")
                st.rerun()  # Force page reload
            else:
                st.error("Invalid username or password")

def register_form():
    """Registration form component"""
    with st.form("Register Form"):
        st.subheader("📝 Create Account")
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        full_name = st.text_input("Full Name (Optional)")
        
        submitted = st.form_submit_button("Register")
        
        if submitted:
            if not username or not email or not password:
                st.error("Please fill all required fields")
                return
                
            if password != confirm_password:
                st.error("Passwords don't match!")
                return
                
            if register_user(username, password, email, full_name):
                st.success("Registration successful! Please login.")
            else:
                st.error("Username or email already exists")

def product_card(product, col):
    with col:
        # Use image_url if available, otherwise use default
        image_url = product.get('image_url', DEFAULT_IMAGE_URL)
        
        try:
            response = requests.get(image_url)
            img = Image.open(BytesIO(response.content))
            st.image(img, use_container_width=True, caption=product['name'])
        except:
            st.image(DEFAULT_IMAGE_URL, use_container_width=True, caption=product['name'])

        # Product details
        st.markdown(f"**{product['name']}**")
        
        # Price display
        if product.get('discount', 0) > 0:
            original_price = product['price'] / (1 - product['discount']/100)
            st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="price-tag">${product['price']:.2f}</span>
                <span style="text-decoration: line-through; color: #666;">${original_price:.2f}</span>
                <span class="discount-badge">{product['discount']}% OFF</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"**${product['price']:.2f}**")
        
        # Action buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🛒 Add to Cart", key=f"add_{product['product_id']}"):
                add_to_cart(product)
        with col2:
            if st.button("🔍 Details", key=f"details_{product['product_id']}"):
                st.session_state.view_product_id = product['product_id']
                st.rerun()
def add_to_cart(product):
    """Add product to cart"""
    for item in st.session_state.cart:
        if item['product_id'] == product['product_id']:
            item['quantity'] += 1
            st.success("Product quantity updated in cart!")
            return
    
    st.session_state.cart.append({
        'product_id': product['product_id'],
        'name': product['name'],
        'price': product['price'],
        'quantity': 1,
        'image_path': product.get('image_path', DEFAULT_IMAGE)
    })
    st.success("Product added to cart!")

def cart_display():
    """Shopping cart display"""
    st.subheader("🛒 Your Shopping Cart")
    
    if not st.session_state.cart:
        st.info("Your cart is empty")
        return
    
    for item in st.session_state.cart:
        col1, col2, col3 = st.columns([1, 3, 1])
        with col1:
            image_path = item['image_path'] if item['image_path'] else DEFAULT_IMAGE
            img = display_image(image_path)
            st.image(img, width=80)
        with col2:
            st.write(f"**{item['name']}**")
            st.write(f"${item['price']:.2f} x {item['quantity']}")
        with col3:
            if st.button("❌", key=f"remove_{item['product_id']}"):
                st.session_state.cart = [i for i in st.session_state.cart if i['product_id'] != item['product_id']]
                st.rerun()
    
    st.divider()
    total = sum(item['price'] * item['quantity'] for item in st.session_state.cart)
    st.subheader(f"Total: ${total:.2f}")
    
    if st.session_state.user:
        if st.button("🚀 Proceed to Checkout", use_container_width=True):
            st.session_state.checkout = True
            st.rerun()
    else:
        st.warning("Please login to proceed to checkout")

def checkout_form():
    """Checkout form"""
    st.subheader("💳 Checkout")
    
    with st.form("Checkout Form"):
        shipping_address = st.text_area("Shipping Address")
        payment_method = st.selectbox("Payment Method", ["Credit Card", "PayPal", "Cash on Delivery"])
        
        if st.form_submit_button("Place Order"):
            if not shipping_address:
                st.error("Please enter shipping address")
                return
            
            try:
                order_id = create_order(
                    st.session_state.user['user_id'],
                    st.session_state.cart,
                    shipping_address,
                    payment_method
                )
                
                st.session_state.cart = []
                st.session_state.checkout = False
                st.success(f"✅ Order placed successfully! Order ID: #{order_id}")
                st.balloons()
            except Exception as e:
                st.error(f"Error placing order: {str(e)}")

def product_detail_page():
    """Product detail page"""
    product = get_product_details(st.session_state.view_product_id)
    if not product:
        st.error("Product not found")
        return
    
    st.title(product['name'])
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Display main product image
        image_path = product['image_path'] if product['image_path'] else DEFAULT_IMAGE
        img = display_image(image_path)
        st.image(img, use_column_width=True)
    
    with col2:
        # Price display
        if product['discount'] > 0:
            original_price = product['price'] / (1 - product['discount']/100)
            st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
                <span style="font-size: 1.5em; color: #ff4b4b; font-weight: bold;">${product['price']:.2f}</span>
                <span style="text-decoration: line-through; color: #666;">${original_price:.2f}</span>
                <span style="background: #ff4b4b; color: white; padding: 3px 8px; border-radius: 4px; font-size: 0.9em;">
                    {product['discount']}% OFF
                </span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"<h3>${product['price']:.2f}</h3>", unsafe_allow_html=True)
        
        # Add to cart button
        if st.button("🛒 Add to Cart", use_container_width=True, type="primary"):
            add_to_cart(product)
            st.success("Added to cart!")
        
        # Product specifications
        st.markdown("### Specifications")
        specs = {
            "Category": product['category_name'],
            "Material": product['material'] or "N/A",
            "Dimensions": product['dimensions'] or "N/A",
            "Color": product['color'] or "N/A",
            "Weight": f"{product['weight']} lbs" if product['weight'] else "N/A",
            "In Stock": f"{product['stock_quantity']} available"
        }
        
        for key, value in specs.items():
            st.markdown(f"**{key}:** {value}")
    
    # Product description
    st.markdown("### Description")
    st.markdown(product['description'] or "No description available.")
    
    # Reviews section
    st.markdown("### Reviews")
    if product['reviews']:
        st.markdown(f"**Average Rating:** {product['avg_rating']:.1f} ⭐ ({len(product['reviews'])} reviews)")
        
        for review in product['reviews']:
            with st.container(border=True):
                cols = st.columns([1, 4])
                with cols[0]:
                    st.markdown(f"**{review['rating']} ⭐**")
                    st.caption(review['review_date'].strftime("%b %d, %Y"))
                with cols[1]:
                    st.markdown(f"**{review['full_name'] or review['username']}**")
                    st.markdown(review['comment'] or "No comment provided")
    else:
        st.info("No reviews yet")
    
    # Add review form
    if st.session_state.user:
        with st.form("add_review_form"):
            st.markdown("### Add Your Review")
            rating = st.slider("Rating", 1, 5, 5)
            comment = st.text_area("Your Review")
            if st.form_submit_button("Submit Review"):
                add_review(product['product_id'], st.session_state.user['user_id'], rating, comment)
                st.success("Thank you for your review!")
                st.rerun()

def user_account_page():
    """User account page"""
    st.title("👤 My Account")
    
    if not st.session_state.user:
        st.error("Please login to view your account")
        return
    
    with st.expander("📝 Personal Information"):
        with st.form("Update Info"):
            email = st.text_input("Email", value=st.session_state.user['email'])
            full_name = st.text_input("Full Name", value=st.session_state.user.get('full_name', ''))
            address = st.text_area("Address", value=st.session_state.user.get('address', ''))
            phone = st.text_input("Phone", value=st.session_state.user.get('phone', ''))
            
            if st.form_submit_button("Update Information"):
                update_user_info(st.session_state.user['user_id'], email, full_name, address, phone)
                st.success("Information updated!")
    
    st.subheader("📦 Order History")
    orders = get_user_orders(st.session_state.user['user_id'])
    
    if not orders:
        st.info("You haven't placed any orders yet")
    else:
        for order in orders:
            with st.expander(f"Order #{order['order_id']} - {order['order_date'].strftime('%b %d, %Y')}"):
                st.write(f"**Status:** {order['status'].capitalize()}")
                st.write(f"**Total:** ${order['total_amount']:.2f}")
                st.write(f"**Items:** {order['item_count']}")
                
                if st.button("View Details", key=f"order_{order['order_id']}"):
                    order_details = get_order_details(order['order_id'])
                    if order_details:
                        for item in order_details['items']:
                            col1, col2, col3 = st.columns([1, 3, 1])
                            with col1:
                                image_path = item['image_path'] if item['image_path'] else DEFAULT_IMAGE
                                img = display_image(image_path)
                                st.image(img, width=50)
                            with col2:
                                st.write(item['name'])
                            with col3:
                                st.write(f"${item['unit_price']:.2f} x {item['quantity']}")

# Admin Product Management Functions
def add_product_form():
    st.markdown("### ➕ Add New Product", unsafe_allow_html=True)
    with st.form("add_product"):
        name = st.text_input("Product Name")
        description = st.text_area("Description")
        price = st.number_input("Price", min_value=0.0, step=0.01)
        stock_quantity = st.number_input("Stock Quantity", min_value=0, step=1)
        category = st.selectbox("Category", [c['name'] for c in get_categories()])
        material = st.text_input("Material")
        dimensions = st.text_input("Dimensions")
        color = st.text_input("Color")
        weight = st.number_input("Weight (lbs)", min_value=0.0)
        discount = st.number_input("Discount (%)", min_value=0.0, max_value=100.0)
        image_url = st.text_input("Image URL")

        submitted = st.form_submit_button("Add Product")
        if submitted:
            category_id = next(c['category_id'] for c in get_categories() if c['name'] == category)
            connection = get_connection()
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO products 
                        (name, description, price, stock_quantity, category_id, material, dimensions, color, weight, discount, image_url) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (name, description, price, stock_quantity, category_id, material, dimensions, color, weight, discount, image_url))
                    connection.commit()
                    st.success("✅ Product added successfully!")
            finally:
                connection.close()

def delete_product(product_id):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
            connection.commit()
    finally:
        connection.close()

def manage_products():
    st.markdown("### 🛠️ Manage Existing Products", unsafe_allow_html=True)
    products = get_products()
    for product in products:
        with st.expander(f"{product['name']} (${product['price']:.2f})"):
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✏️ Edit", key=f"edit_{product['product_id']}"):
                    st.session_state.edit_product = product
            with col2:
                if st.button("🗑️ Delete", key=f"delete_{product['product_id']}"):
                    delete_product(product['product_id'])
                    st.success("Product deleted!")
                    st.rerun()

def edit_product_form():
    product = st.session_state.get("edit_product")
    if not product:
        return

    st.markdown(f"### ✏️ Edit Product: {product['name']}", unsafe_allow_html=True)
    with st.form("edit_product_form"):
        name = st.text_input("Product Name", value=product['name'])
        description = st.text_area("Description", value=product['description'])
        price = st.number_input("Price", value=float(product['price']), step=0.01)
        stock = st.number_input("Stock Quantity", value=int(product['stock_quantity']), step=1)
        discount = st.number_input("Discount (%)", value=float(product['discount']), min_value=0.0, max_value=100.0, step=0.1)
        image_url = st.text_input("Image URL", value=product['image_url'])
        submit = st.form_submit_button("Update Product")

        if submit:
            connection = get_connection()
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        UPDATE products 
                        SET name=%s, description=%s, price=%s, stock_quantity=%s, discount=%s, image_url=%s 
                        WHERE product_id=%s
                    """, (name, description, price, stock, discount, image_url, product['product_id']))
                    connection.commit()
                    st.success("✅ Product updated successfully!")
                    del st.session_state.edit_product
                    st.rerun()
            finally:
                connection.close()


def admin_dashboard():
    st.title("📊 Admin Dashboard")
    if not st.session_state.get('user') or not st.session_state.user.get('is_admin'):
        st.error("You don't have permission to access this page")
        return

    if st.button("🔄 Initialize Database"):
        initialize_database()
        st.rerun()

    tabs = st.tabs(["📈 Analytics", "🧾 Orders", "🛒 Products"])

    # Tab 1: Analytics
    with tabs[0]:
        sales_data = get_sales_data()
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Revenue", f"${sales_data['total_revenue']:,.2f}")
        with col2:
            st.metric("Total Orders", sales_data['total_orders'])
        with col3:
            st.metric("Avg. Order Value", f"${sales_data['avg_order_value']:,.2f}")
        with col4:
            st.metric("Active Products", sales_data['active_products'])

        st.subheader("📊 Daily Sales")
        df_sales = pd.DataFrame(sales_data['daily_sales'])
        if not df_sales.empty and 'date' in df_sales.columns and 'amount' in df_sales.columns:
            fig = px.line(df_sales, x='date', y='amount', title='Daily Sales')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No daily sales data available.")

        st.subheader("📂 Sales by Category")
        df_categories = pd.DataFrame(sales_data['sales_by_category'])
        if not df_categories.empty and 'category' in df_categories.columns and 'sales' in df_categories.columns:
            fig2 = px.pie(df_categories, values='sales', names='category', hole=0.3)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No sales by category data available.")

    # Tab 2: Orders
    with tabs[1]:
        st.subheader("🧾 Recent Orders")
        orders = get_recent_orders(10)
        st.dataframe(pd.DataFrame(orders), use_container_width=True, hide_index=True)

    # Tab 3: Product Management
    with tabs[2]:
        add_product_form()
        manage_products()
        edit_product_form()

def show_shop_page():
    """Shop page with product filtering"""
    st.markdown("<h1 style='text-align: center;'>🛍️ Our Collection</h1>", unsafe_allow_html=True)
    
    # Filters
    with st.expander("🔍 Filters", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            categories = get_categories()
            category_options = ["All"] + [cat['name'] for cat in categories]
            selected_category = st.selectbox("Category", category_options)
        with col2:
            price_range = st.slider("Price Range (₹)", 0, 200000, (1000, 100000))
        with col3:
            sort_by = st.selectbox("Sort By", ["Featured", "Price: Low to High", "Price: High to Low", "Newest"])
    
    # Display products
    products = get_products(
        category=selected_category if selected_category != "All" else None,
        min_price=price_range[0],
        max_price=price_range[1],
        sort_by=sort_by
    )
    
    if not products:
        st.info("No products found matching your criteria")
    else:
        cols = st.columns(4)
        for idx, product in enumerate(products):
            product_card(product, cols[idx % 4])

def show_home_page():
    with open("home_page.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    st.components.v1.html(html_content, width=None, height=2000, scrolling=True)

# ============================================
# 🌐 Main App
# ============================================
def main():
    # Initialize database and styles
    initialize_database()
    set_custom_style()
    
    # Sidebar Configuration
    with st.sidebar:
        # Shop logo and title
        st.markdown("""
        <div style="text-align: center;">
            <h1 style="color: #4b6cb7; margin-bottom: 0;">🛋️✨</h1>
            <h2 style="color: #4b6cb7; margin-top: 0;">Luxury Furniture Haven</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Navigation
        if st.session_state.user:
            st.success(f"Welcome, {st.session_state.user.get('full_name', st.session_state.user['username'])}!")
            
            # Admin gets extra options
            if st.session_state.user.get('is_admin'):
                menu_options = ["🌟 Home", "🛍️ Shop", "🛒 Cart", "👤 Account", "⚙️ Admin"]
            else:
                menu_options = ["🌟 Home", "🛍️ Shop", "🛒 Cart", "👤 Account"]
                
            selected = option_menu(
                menu_title=None,
                options=menu_options,
                icons=None,
                default_index=0,
                styles={
                    "container": {"padding": "0!important"},
                    "nav-link": {"font-size": "16px", "margin": "5px 0", "border-radius": "5px"},
                    "nav-link-selected": {"background-color": "#4b6cb7"},
                }
            )
            
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.user = None
                st.session_state.cart = []
                st.rerun()
                
        else:
            selected = option_menu(
                menu_title=None,
                options=["🌟 Home", "🛍️ Shop", "🔑 Login", "📝 Register"],
                icons=None,
                default_index=0,
                styles={
                    "container": {"padding": "0!important"},
                    "nav-link": {"font-size": "16px", "margin": "5px 0", "border-radius": "5px"},
                    "nav-link-selected": {"background-color": "#4b6cb7"},
                }
            )
        
        st.markdown("---")
        
        # Special offers banner
        st.markdown("""
        <div style="background-color: #fff4e6; padding: 10px; border-radius: 10px; text-align: center;">
            <h4 style="color: #ff6b6b; margin: 0;">🎉 Summer Sale!</h4>
            <p style="margin: 5px 0; font-size: 14px;">Up to 50% off selected items</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Contact info
        st.markdown("""
        <div style="text-align: center;">
            <p style="font-size: 14px;">📞 +1 (555) 123-4567</p>
            <p style="font-size: 14px;">✉️ hello@luxuryfurniture.com</p>
            <p style="font-size: 14px;">🏠 123 Design Street, Furniture City</p>
        </div>
        """, unsafe_allow_html=True)

    # Page Routing
    if selected == "🌟 Home":
        show_home_page()
    elif selected == "🛍️ Shop":
        show_shop_page()
    elif selected == "🛒 Cart":
        cart_display()
        if st.session_state.get('checkout'):
            checkout_form()
    elif selected == "👤 Account":
        user_account_page()
    elif selected == "⚙️ Admin":
        admin_dashboard()
    elif selected == "🔑 Login":
        login_form()
    elif selected == "📝 Register":
        register_form()
    
    # Handle product detail view
    if st.session_state.get('view_product_id'):
        product_detail_page()

if __name__ == "__main__":
    main()
