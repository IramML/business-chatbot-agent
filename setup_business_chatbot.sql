CREATE DATABASE IF NOT EXISTS business_chatbot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE business_chatbot;

CREATE USER IF NOT EXISTS 'chatbot_user'@'%' IDENTIFIED BY 'ChangeMe123!';
GRANT SELECT, INSERT, UPDATE, DELETE ON business_chatbot.* TO 'chatbot_user'@'%';
FLUSH PRIVILEGES;

CREATE TABLE IF NOT EXISTS products (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  description TEXT,
  category VARCHAR(60),
  price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  stock INT UNSIGNED NOT NULL DEFAULT 0,
  image_url VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_products_category (category)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS business_hours (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  weekday TINYINT UNSIGNED NOT NULL,
  open_time TIME NOT NULL,
  close_time TIME NOT NULL,
  is_closed BOOLEAN NOT NULL DEFAULT 0,
  UNIQUE KEY uniq_weekday (weekday)
) ENGINE=InnoDB;


CREATE TABLE IF NOT EXISTS conversations (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  escalated BOOLEAN NOT NULL DEFAULT 0,
  notes TEXT
) ENGINE=InnoDB;

INSERT INTO products (name, description, category, price, stock, image_url) VALUES
  ('Specialty Coffee 250 g', 'Arabica variety medium roast', 'Beverages', 120.00, 50, 'https://example.com/img/cafe.jpg'),
  ('Thermal Mug 350 ml', 'Double wall stainless steel', 'Accessories', 199.00, 30, 'https://example.com/img/taza.jpg'),
  ('Artisan Cookies 6 pcs', 'Made with oats and chocolate chips', 'Snacks', 75.00, 100, 'https://example.com/img/galletas.jpg'),
  ('Logo T-shirt', '100% cotton unisex', 'Merch', 249.00, 40, 'https://example.com/img/camiseta.jpg'),
  ('Gift Card $500', 'Credit to use in store', 'Gift', 500.00, 200, 'https://example.com/img/giftcard.jpg');

INSERT INTO business_hours (weekday, open_time, close_time, is_closed) VALUES
  (0,'09:00','18:00',0),
  (1,'09:00','18:00',0),
  (2,'09:00','18:00',0),
  (3,'09:00','18:00',0),
  (4,'09:00','18:00',0),
  (5,'10:00','14:00',0),
  (6,'00:00','00:00',1);

INSERT INTO conversations (escalated, notes) VALUES
  (0,'Inquiry about product availability'),
  (1,'Customer requests return, escalate to support');
