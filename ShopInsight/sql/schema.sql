PRAGMA foreign_keys = ON;
CREATE TABLE product_categories (category_id INTEGER PRIMARY KEY, category_name TEXT NOT NULL UNIQUE);
CREATE TABLE customers (customer_id TEXT PRIMARY KEY, customer_name TEXT NOT NULL, customer_city TEXT NOT NULL, customer_state TEXT NOT NULL);
CREATE TABLE sellers (seller_id TEXT PRIMARY KEY, seller_name TEXT NOT NULL, seller_city TEXT, seller_state TEXT);
CREATE TABLE products (product_id TEXT PRIMARY KEY, product_name TEXT NOT NULL, product_category TEXT NOT NULL REFERENCES product_categories(category_name),
  base_price REAL CHECK (base_price > 0), weight_kg REAL);
CREATE TABLE orders (order_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  order_status TEXT NOT NULL CHECK (order_status IN ('delivered','shipped','canceled','processing','unavailable','approved')),
  order_purchase_date TEXT NOT NULL, order_delivered_date TEXT, order_estimated_date TEXT, delivery_days REAL, is_late INTEGER DEFAULT 0);
CREATE TABLE order_items (order_id TEXT NOT NULL REFERENCES orders(order_id), order_item_id INTEGER NOT NULL,
  product_id TEXT NOT NULL REFERENCES products(product_id), seller_id TEXT NOT NULL REFERENCES sellers(seller_id),
  quantity INTEGER NOT NULL CHECK (quantity > 0), price REAL NOT NULL CHECK (price > 0), freight_value REAL DEFAULT 0, PRIMARY KEY (order_id, order_item_id));
CREATE TABLE payments (order_id TEXT NOT NULL REFERENCES orders(order_id), payment_sequential INTEGER NOT NULL,
  payment_type TEXT NOT NULL, payment_installments INTEGER, payment_value REAL NOT NULL CHECK (payment_value >= 0), PRIMARY KEY (order_id, payment_sequential));
CREATE TABLE reviews (review_id TEXT PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders(order_id), review_score INTEGER NOT NULL CHECK (review_score BETWEEN 1 AND 5), review_date TEXT);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_purchase_date);
CREATE INDEX idx_orders_status ON orders(order_status);
CREATE INDEX idx_items_order ON order_items(order_id);
CREATE INDEX idx_items_product ON order_items(product_id);
CREATE INDEX idx_products_cat ON products(product_category);
CREATE INDEX idx_reviews_order ON reviews(order_id);
CREATE INDEX idx_payments_order ON payments(order_id);
