-- File Handling so that the database can be created and used without errors if it already exists.
DROP DATABASE IF EXISTS bookstore;
CREATE DATABASE bookstore;
USE bookstore;

-- TABLES SCHEMA 

-- Author table to store information about authors.
CREATE TABLE author (
    AuthorID INT PRIMARY KEY AUTO_INCREMENT,
    AuthorName VARCHAR(30) NOT NULL,
    DOB DATE,
    Gender VARCHAR(10),
    NetWorth FLOAT,
    Nationality VARCHAR(20)
);


-- Book table to store information about books, including a foreign key reference to the author.
CREATE TABLE book (
    BookID INT PRIMARY KEY AUTO_INCREMENT,
    BookName VARCHAR(50) NOT NULL,
    AuthorID INT NOT NULL,
    Genre VARCHAR(15),
    Publisher VARCHAR(30),
    ReleaseDate DATE NOT NULL,
    FOREIGN KEY (AuthorID) REFERENCES author(AuthorID)
);

-- Creating the store table to hold information about different bookstore locations, 
--including their operating hours and days open.
CREATE TABLE store (
    StoreID INT PRIMARY KEY AUTO_INCREMENT,
    StoreName VARCHAR(30) NOT NULL,
    PhoneNumber VARCHAR(15) NOT NULL,
    Location VARCHAR(200) NOT NULL,
    OpenTime TIME,
    CloseTime TIME,
    DaysOpen VARCHAR(40)
);

-- Table to store information about buyers
CREATE TABLE buyer (
    BuyerID INT PRIMARY KEY AUTO_INCREMENT,
    BuyerName VARCHAR(30) NOT NULL,
    PhoneNumber VARCHAR(15) NOT NULL,
    Address VARCHAR(50) NOT NULL,
    PaymentMethod VARCHAR(10) NOT NULL,
    IsActive TINYINT(1) NOT NULL DEFAULT 1
);

-- Inventory table to manage the stock of books available in each store. 
-- Foreign keys reference the book and store tables to ensure data integrity.
CREATE TABLE inventory (
    InventoryID INT PRIMARY KEY AUTO_INCREMENT,
    BookID INT NOT NULL,
    StoreID INT NOT NULL,
    Price FLOAT NOT NULL,
    Quantity INT NOT NULL,
    IsActive TINYINT(1) NOT NULL DEFAULT 1,
    FOREIGN KEY (BookID) REFERENCES book(BookID),
    FOREIGN KEY (StoreID) REFERENCES store(StoreID)
);

-- Orders table to track purchases made by buyers, including the quantity of books ordered.
-- Foreign keys reference the book, store, and buyer tables to maintain data integrity.
CREATE TABLE orders (
    OrderID INT PRIMARY KEY AUTO_INCREMENT,
    BookID INT NOT NULL,
    StoreID INT NOT NULL,
    BuyerID INT NOT NULL,
    BookQuantity INT NOT NULL,
    FOREIGN KEY (BookID) REFERENCES book(BookID),
    FOREIGN KEY (StoreID) REFERENCES store(StoreID),
    FOREIGN KEY (BuyerID) REFERENCES buyer(BuyerID)
);

-- Cart table to manage the items that buyers have added to their shopping cart before finalizing a purchase.
-- Foreign keys reference the inventory, buyer, and store tables to ensure that the items in the cart are valid and available.
CREATE TABLE cart (
    CartID INT PRIMARY KEY AUTO_INCREMENT,
    InventoryID INT NOT NULL,
    BuyerID INT NOT NULL,
    StoreID INT NOT NULL,
    BookQuantity INT NOT NULL,
    FOREIGN KEY (InventoryID) REFERENCES inventory(InventoryID),
    FOREIGN KEY (BuyerID) REFERENCES buyer(BuyerID),
    FOREIGN KEY (StoreID) REFERENCES store(StoreID)
);

-- INDEXES

-- Creating indexes on frequently queried columns to improve query performance.
-- This applies for authors, books, book genres, and the inventory of books in stores.
-- This helps with filtering for the interface.
CREATE INDEX idx_author_name ON author(AuthorName);
-- The following code was originally: CREATE INDEX idx_book_name
-- I asked AI how I should do this and if I was correct then fixed it according to their directions
CREATE INDEX idx_book_name ON book(BookName);
-- end of code from LLM
CREATE INDEX idx_book_genre ON book(Genre);
CREATE INDEX idx_inventory_store_book ON inventory(StoreID, BookID);


-- SAMPLE DATA
-- The sample data for each table is provided below. 
-- This data can be used to test the functionality of the database and to demonstrate 
-- how the different tables relate to each other.


INSERT INTO author (AuthorName, DOB, Gender, NetWorth, Nationality) VALUES
('George Orwell', '1903-06-25', 'Male', 1000000.00, 'British'),
('Jane Austen', '1775-12-16', 'Female', 2500000.00, 'British'),
('Haruki Murakami', '1949-01-12', 'Male', 50000000.00, 'Japanese'),
('Octavia E. Butler', '1947-06-22', 'Female', 3500000.00, 'American'),
('Gabriel Garcia Marquez', '1927-03-06', 'Male', 40000000.00, 'Colombian'),
('Agatha Christie', '1890-09-15', 'Female', 600000000.00, 'British');

INSERT INTO book (BookName, AuthorID, Genre, Publisher, ReleaseDate) VALUES
('1984', 1, 'Sci-Fi', 'Secker & Warburg', '1949-06-08'),
('Animal Farm', 1, 'Satire', 'Secker & Warburg', '1945-08-17'),
('Pride and Prejudice', 2, 'Romance', 'T. Egerton', '1813-01-28'),
('Kafka on the Shore', 3, 'Fantasy', 'Shinchosha', '2002-09-12'),
('Norwegian Wood', 3, 'Fiction', 'Kodansha', '1987-09-04'),
('Kindred', 4, 'Sci-Fi', 'Doubleday', '1979-06-01'),
('One Hundred Years of Solitude', 5, 'Magic Realism', 'Harper & Row', '1967-05-30'),
('Murder on the Orient Express', 6, 'Mystery', 'Collins Crime Club', '1934-01-01');

INSERT INTO store (StoreName, PhoneNumber, Location, OpenTime, CloseTime, DaysOpen) VALUES
('City Lights Books', '415-555-0101', '261 Columbus Ave, San Francisco, CA', '10:00:00', '22:00:00', 'Mon-Sun'),
('Powell City of Books', '503-555-0142', '1005 W Burnside St, Portland, OR', '09:00:00', '21:00:00', 'Mon-Sun'),
('Strand Bookstore', '212-555-0188', '828 Broadway, New York, NY', '10:00:00', '20:00:00', 'Mon-Sat'),
('The Last Bookstore', '213-555-0199', '453 S Spring St, Los Angeles, CA', '11:00:00', '20:00:00', 'Tue-Sun');

INSERT INTO buyer (BuyerName, PhoneNumber, Address, PaymentMethod, IsActive) VALUES
('Alice Johnson', '415-555-0211', '742 Evergreen Ter, San Francisco, CA', 'Credit', 1),
('Marcus Vance', '503-555-0222', '128 NW Couch St, Portland, OR', 'Debit', 1),
('Elena Rostova', '212-555-0233', '450 W 33rd St, New York, NY', 'PayPal', 1),
('David Kim', '213-555-0244', '910 S Broadway, Los Angeles, CA', 'Apple Pay', 1),
('Sofia Martinez', '619-555-0255', '305 Harbor Dr, San Diego, CA', 'Cash', 1);

INSERT INTO inventory (BookID, StoreID, Price, Quantity, IsActive) VALUES
(1, 1, 15.99, 25, 1),
(2, 1, 12.50, 18, 1),
(3, 2, 14.00, 30, 1),
(4, 2, 18.99, 12, 1),
(5, 3, 16.50, 20, 1),
(6, 3, 17.25, 15, 1),
(7, 4, 19.99, 10, 1),
(8, 4, 13.75, 22, 1),
(1, 3, 16.00, 14, 1),
(4, 1, 18.50, 9, 1);

INSERT INTO orders (BookID, StoreID, BuyerID, BookQuantity) VALUES
(1, 1, 1, 2),
(3, 2, 2, 1),
(5, 3, 3, 3),
(7, 4, 4, 1),
(8, 4, 5, 2),
(4, 1, 1, 1);

INSERT INTO cart (InventoryID, BuyerID, StoreID, BookQuantity) VALUES
(2, 1, 1, 1),
(4, 2, 2, 2),
(6, 3, 3, 1),
(7, 4, 4, 1),
(9, 5, 3, 2);

-- DATABASE VIEWS

-- Creating a view to provide a summary of past orders, including buyer information, book details, and store information.

CREATE VIEW vPastOrders AS
SELECT
    o.OrderID,
    o.BuyerID,
    bu.BuyerName,
    b.BookID,
    b.BookName,
    a.AuthorName,
    b.Genre,
    s.StoreID,
    s.StoreName,
    o.BookQuantity,
    COALESCE(i.Price, 0.00) AS UnitPrice,
    ROUND(o.BookQuantity * COALESCE(i.Price, 0.00), 2) AS LineTotal
FROM orders o
JOIN buyer bu ON o.BuyerID = bu.BuyerID
JOIN book b ON o.BookID = b.BookID
JOIN author a ON b.AuthorID = a.AuthorID
JOIN store s ON o.StoreID = s.StoreID
LEFT JOIN inventory i ON o.BookID = i.BookID AND o.StoreID = i.StoreID
ORDER BY o.OrderID DESC;

-- Creating a view to provide a summary of the current inventory in each store, including book details, author information, and pricing.
CREATE VIEW vStoreInventory AS
SELECT
    i.InventoryID,
    i.StoreID,
    s.StoreName,
    b.BookID,
    b.BookName,
    a.AuthorName,
    b.Genre,
    b.Publisher,
    i.Price,
    i.Quantity,
    i.IsActive
FROM inventory i
JOIN store s ON i.StoreID = s.StoreID
JOIN book b ON i.BookID = b.BookID
JOIN author a ON b.AuthorID = a.AuthorID;
