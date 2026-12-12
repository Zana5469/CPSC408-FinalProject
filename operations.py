"""
operations.py
CPSC 408 Final Project - Girard's Bookstore
Database management class handling all MySQL queries, transactions, views,
and CSV report exports.
"""

import csv
import mysql.connector
from mysql.connector import Error


class BookstoreDB:

    #Establishes a connection to the MySQL database
    def get_connection(self):
        """Creates and returns a new MySQL database connection."""
        return mysql.connector.connect(
            host="localhost",      
            port=3306,             
            user="root",           # <-- Fill in your DB username
            password="CPSC408!",    # <-- Make sure to change password!
            database="bookstore",
        )

    #Tests the connection to the MySQL database
    def test_connection(self):
        try:
            conn = self.get_connection()
            if conn and conn.is_connected():
                conn.close()
                return True, "Connected: MySQL (bookstore)"
            return False, "Disconnected"
        except Error as err:
            return False, f"DB Error: {err.msg}"

        
    # ACCOUNT LOGIN AND REGISTRATION METHODS
    #Combines active buyer accounts and store partner accounts for the sample login list 
    def get_sample_accounts(self):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            # The code below was originally: 
            # SELECT ‘Buyer’, BuyerID, BuyerName, PhoneNumber, Address
            # FROM buyer
            # UNION ALL
            # SELECT ‘Store’, StoreID, StoreName, PhoneNumber, Location
            # FROM store 
            # This would hrow an error for the soft delete without using IsActive. I asked Gemini how to do this and what the fixed code is.
            query = """
                SELECT 'Buyer' AS AccountType, BuyerID, BuyerName, PhoneNumber,
                       CONCAT(Address, ' (', PaymentMethod, ')') AS Details
                FROM buyer
                WHERE IsActive = 1
                UNION ALL
                SELECT 'Store' AS AccountType, StoreID, StoreName, PhoneNumber,
                       Location AS Details
                FROM store;
            """
            # end of copied code from LLM
            cur.execute(query)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    #Checks buyer credentials using either a numeric BuyerID or a full name and phone number combination 
    def login_buyer(self, name_or_id, phone):
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            val = name_or_id.strip()
            ph = phone.strip()
            if val.isdigit():
                query = """
                    SELECT BuyerID, BuyerName, PhoneNumber, Address, PaymentMethod
                    FROM buyer
                    WHERE BuyerID = %s AND PhoneNumber = %s AND IsActive = 1;
                """
                cur.execute(query, (int(val), ph))
            else:
                query = """
                    SELECT BuyerID, BuyerName, PhoneNumber, Address, PaymentMethod
                    FROM buyer
                    WHERE BuyerName LIKE %s AND PhoneNumber LIKE %s AND IsActive = 1;
                """
                cur.execute(query, (val, ph))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    #Creates a new buyer record after checking for duplicate name/phone pairs.
    def register_buyer(self, name, phone, address, payment_method):
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                 # the code below was originally and would throw an error: 
                  # SELECT BuyerID
                  # FROM buyer
                  # WHERE BuyerName like ‘%’ and PhoneNumber like ‘%’
                  # If exist, return “False, “Account already exists”, None
                  # INSERT INTO buyer(BuyerName, PhoneNumber, Address, PaymentMethod)
                  # VALUES(%,%,%,%)
                  # connection.commit()
                  # cursor.lastrowid
                  # buyer_dict{BuyerID, BuyerName, PhoneNumber, Address, PaymentMethod}
                  # I asked Gemini if it was good or how to fix it
                "SELECT BuyerID FROM buyer WHERE BuyerName = %s AND PhoneNumber = %s;",
                # end of LLM code
                (name, phone),
            )
            if cur.fetchone():
                return False, "An account with that Name and Phone Number already exists.", None

            cur.execute(
                 # the code below was originally and would throw an error: 
                  # SELECT BuyerID
                  # FROM buyer
                  # WHERE BuyerName like ‘%’ and PhoneNumber like ‘%’
                  # If exist, return “False, “Account already exists”, None
                  # INSERT INTO buyer(BuyerName, PhoneNumber, Address, PaymentMethod)
                  # VALUES(%,%,%,%)
                  # connection.commit()
                  # cursor.lastrowid
                  # buyer_dict{BuyerID, BuyerName, PhoneNumber, Address, PaymentMethod}
                  # I asked Gemini if it was good or how to fix it
                """
                INSERT INTO buyer (BuyerName, PhoneNumber, Address, PaymentMethod, IsActive)
                VALUES (%s, %s, %s, %s, 1);
                """,
                # IsActive was added by us later without AI
                # end of LLM code
                (name, phone, address, payment_method),
            )
            conn.commit()
            new_id = cur.lastrowid

            cur.execute(
                """
                SELECT BuyerID, BuyerName, PhoneNumber, Address, PaymentMethod
                FROM buyer
                WHERE BuyerID = %s;
                """,
                (new_id,),
            )
            return True, f"Account created for {name} (Buyer #{new_id})!", cur.fetchone()
        except Error as err:
            conn.rollback()
            return False, str(err), None
        finally:
            cur.close()
            conn.close()

    #Authenticates a store partner using StoreID or StoreName and phone number.
    def login_store(self, name_or_id, phone):
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            val = name_or_id.strip()
            ph = phone.strip()
            if val.isdigit():
                query = """
                    SELECT StoreID, StoreName, PhoneNumber, Location
                    FROM store
                    WHERE StoreID = %s AND PhoneNumber = %s;
                """
                cur.execute(query, (int(val), ph))
            else:
                query = """
                    SELECT StoreID, StoreName, PhoneNumber, Location
                    FROM store
                    WHERE StoreName LIKE %s AND PhoneNumber LIKE %s;
                """
                cur.execute(query, (val, ph))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    # CATALOG SEARCH, FILTERS & DETAILED INFO LOOKUPS

    #Retrieves the available genres, authors, and store names for populating search filter dropdowns.
    def get_filter_options(self):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT DISTINCT Genre FROM book WHERE Genre IS NOT NULL ORDER BY Genre ASC;")
            genres = ["All"] + [row[0] for row in cur.fetchall()]

            cur.execute("SELECT DISTINCT AuthorName FROM author ORDER BY AuthorName ASC;")
            authors = ["All"] + [row[0] for row in cur.fetchall()]

            cur.execute("SELECT DISTINCT StoreName FROM store ORDER BY StoreName ASC;")
            stores = ["All"] + [row[0] for row in cur.fetchall()]

            return {"genres": genres, "authors": authors, "stores": stores}
        finally:
            cur.close()
            conn.close()

    #Searches for books based on various criteria with a mix of queries and subqueries.
    # The catalog search query is designed to be flexible, allowing for partial matches and optional filters as designated by the user.
    def search_books(self, search_text="", genre="All", author="All", store="All", never_ordered_only=False):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT
                    i.InventoryID,
                    b.BookName,
                    a.AuthorName,
                    b.Genre,
                    b.Publisher,
                    s.StoreName,
                    i.Price,
                    i.Quantity,
                    b.BookID,
                    a.AuthorID,
                    s.StoreID
                FROM inventory AS i
                INNER JOIN book AS b ON i.BookID = b.BookID
                INNER JOIN author AS a ON b.AuthorID = a.AuthorID
                INNER JOIN store AS s ON i.StoreID = s.StoreID
                WHERE i.Quantity > 0 AND i.IsActive = 1
            """
            params = []     #Store parameter values separately to prevent SQL injection and allow for dynamic query building.

            #Add a partial-match search across book title, author, and publisher fields if search_text is provided.
            if search_text and search_text.strip():
                pattern = f"%{search_text.strip()}%"
                query += " AND (b.BookName LIKE %s OR a.AuthorName LIKE %s OR b.Publisher LIKE %s)"
                params.extend([pattern, pattern, pattern])

            #Add each optional filter only when the user selected a specific value to avoid unnecessary filtering.
            if genre and genre != "All":
                query += " AND i.BookID IN (SELECT BookID FROM book WHERE Genre = %s)"
                params.append(genre)

            #Add author filter only if a specific author is selected.
            if author and author != "All":
                query += " AND a.AuthorName = %s"
                params.append(author)

            #Add store filter only if a specific store  is selected. 
            if store and store != "All":
                query += " AND s.StoreName = %s"
                params.append(store)

            ##Exclude books that appear in the orders table when this filter is enabled. 
            if never_ordered_only:
                query += """
                    AND b.BookID NOT IN (
                        SELECT DISTINCT o.BookID
                        FROM orders AS o
                    )
                """

            query += " ORDER BY b.BookName ASC;"
            cur.execute(query, tuple(params))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    #Retrieves contact details and operating hours for a specific store based on its StoreID.
    def get_store_info(self, store_id):
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT StoreName, PhoneNumber, Location, OpenTime, CloseTime, DaysOpen
                FROM store
                WHERE StoreID = %s;
            """
            cur.execute(query, (store_id,))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    # Retrieves detailed biographical information for a specific author based on their AuthorID.
    def get_author_info(self, author_id):
        """Fetches detailed biographical info for an author."""
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT AuthorName, DOB, Gender, NetWorth, Nationality
                FROM author
                WHERE AuthorID = %s;
            """
            cur.execute(query, (author_id,))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    # Retrieves detailed publication information for a specific book, including its author, based on the BookID.
    def get_book_info(self, book_id):
        """Fetches publication details for a book joined with its author."""
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT b.BookName, a.AuthorName, b.Genre, b.Publisher, b.ReleaseDate
                FROM book AS b
                INNER JOIN author AS a ON b.AuthorID = a.AuthorID
                WHERE b.BookID = %s;
            """
            cur.execute(query, (book_id,))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()


    # INVENTORY OPERATIONS (For Store Admins)
    #Retrievs active, in-stock books for the quick-add dropdown on the cart page. 
    def get_active_inventory_choices(self):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT InventoryID, BookName, StoreName, Price, Quantity
                FROM vStoreInventory
                WHERE Quantity > 0 AND IsActive = 1
                ORDER BY BookName ASC;
            """
            cur.execute(query)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    # SHOPPING CART OPERATIONS (For Buyers)

    #Adds a book to the buyer's shopping cart after validating stock availability and existing cart quantities.
    def add_to_cart(self, buyer_id, inventory_id, quantity):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT Quantity, StoreID FROM inventory WHERE InventoryID = %s AND IsActive = 1;",
                (inventory_id,),
            )
            inv = cur.fetchone()
            if not inv or inv[0] <= 0:
                return False, "Sorry, this book is currently sold out."

            available_stock, store_id = inv[0], inv[1]

            cur.execute(
                "SELECT CartID, BookQuantity FROM cart WHERE BuyerID = %s AND InventoryID = %s;",
                (buyer_id, inventory_id),
            )
            existing = cur.fetchone()
            current_in_cart = existing[1] if existing else 0

            if current_in_cart + quantity > available_stock:
                return False, "Requested quantity exceeds available store inventory."

            if existing:
                cur.execute(
                    "UPDATE cart SET BookQuantity = %s WHERE CartID = %s;",
                    (current_in_cart + quantity, existing[0]),
                )
            else:
                cur.execute(
                    """
                    INSERT INTO cart (InventoryID, BuyerID, StoreID, BookQuantity)
                    VALUES (%s, %s, %s, %s);
                    """,
                    (inventory_id, buyer_id, store_id, quantity),
                )

            conn.commit()
            return True, "Book added to your shopping cart."
        except Error as err:
            conn.rollback()
            return False, str(err)
        finally:
            cur.close()
            conn.close()

    #Gets all items in a buyer's shopping cart, including book details, store info, and calculated subtotals.
    def get_cart_items(self, buyer_id):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT
                    c.CartID,
                    byr.BuyerName,
                    b.BookName,
                    s.StoreName,
                    i.Price AS UnitPrice,
                    c.BookQuantity AS CartQty,
                    i.Quantity AS InStock,
                    (c.BookQuantity * i.Price) AS Subtotal,
                    a.AuthorName,
                    DENSE_RANK() OVER (ORDER BY s.StoreID ASC) AS StoreCartID
                FROM cart AS c
                INNER JOIN buyer AS byr ON c.BuyerID = byr.BuyerID
                INNER JOIN inventory AS i ON c.InventoryID = i.InventoryID
                INNER JOIN book AS b ON i.BookID = b.BookID
                INNER JOIN author AS a ON b.AuthorID = a.AuthorID
                INNER JOIN store AS s ON i.StoreID = s.StoreID
                WHERE c.BuyerID = %s
                ORDER BY s.StoreID ASC, c.CartID ASC;
            """
            cur.execute(query, (buyer_id,))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    #Calculate the total number of books and total cost in the buyer cart 
    def get_cart_summary(self, buyer_id):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT
                    COALESCE(SUM(c.BookQuantity), 0),
                    COALESCE(SUM(c.BookQuantity * i.Price), 0)
                FROM cart AS c
                INNER JOIN inventory AS i ON c.InventoryID = i.InventoryID
                WHERE c.BuyerID = %s;
            """
            cur.execute(query, (buyer_id,))
            row = cur.fetchone()
            if row:
                return row[0], row[1]
            return 0, 0.0
        finally:
            cur.close()
            conn.close()

    #Updates the quantity of an existing cart line item after validating stock.
    def update_cart_quantity(self, cart_id, new_qty):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                SELECT i.Quantity
                FROM cart AS c
                INNER JOIN inventory AS i ON c.InventoryID = i.InventoryID
                WHERE c.CartID = %s;
                """,
                (cart_id,),
            )
            row = cur.fetchone()
            if not row:
                return False, "Cart item not found."
            if new_qty > row[0]:
                return False, "Requested quantity exceeds available store inventory."

            cur.execute("UPDATE cart SET BookQuantity = %s WHERE CartID = %s;", (new_qty, cart_id))
            conn.commit()
            return True, "Cart quantity updated."
        except Error as err:
            conn.rollback()
            return False, str(err)
        finally:
            cur.close()
            conn.close()

    #Deletes a single item from the shopping cart 
    def remove_cart_item(self, cart_id):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM cart WHERE CartID = %s;", (cart_id,))
            conn.commit()
            return True, "Item removed from cart."
        except Error as err:
            conn.rollback()
            return False, str(err)
        finally:
            cur.close()
            conn.close()

    #CHECKOUT AND ORDER PROCESSING METHODS

    #Update a buyer's delivery address and payment method before finalizing the order.
    def update_buyer_details(self, buyer_id, address, payment_method):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "UPDATE buyer SET Address = %s, PaymentMethod = %s WHERE BuyerID = %s;",
                (address, payment_method, buyer_id),
            )
            conn.commit()
            return True, "Delivery address and payment method updated."
        except Error as err:
            conn.rollback()
            return False, str(err)
        finally:
            cur.close()
            conn.close()

    #Checkout and process an order, updating inventory and clearing the cart within a transaction.
    def checkout_order(self, buyer_id, simulate_failure=False):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            conn.start_transaction()

            cur.execute(
                """
                SELECT c.InventoryID, i.BookID, i.StoreID, c.BookQuantity, i.Quantity, b.BookName
                FROM cart AS c
                INNER JOIN inventory AS i ON c.InventoryID = i.InventoryID
                INNER JOIN book AS b ON i.BookID = b.BookID
                WHERE c.BuyerID = %s
                FOR UPDATE;
                """,
                (buyer_id,),
            )
            items = cur.fetchall()
            if not items:
                conn.rollback()
                return False, "Your cart is empty. Add items before checking out."

            for inv_id, book_id, store_id, qty, stock, book_name in items:
                if qty > stock:
                    raise ValueError(f"Insufficient stock for '{book_name}'.")

                cur.execute(
                    """
                    INSERT INTO orders (BookID, StoreID, BuyerID, BookQuantity)
                    VALUES (%s, %s, %s, %s);
                    """,
                    (book_id, store_id, buyer_id, qty),
                )
                cur.execute(
                    "UPDATE inventory SET Quantity = Quantity - %s WHERE InventoryID = %s;",
                    (qty, inv_id),
                )

            cur.execute("DELETE FROM cart WHERE BuyerID = %s;", (buyer_id,))

            if simulate_failure:
                raise RuntimeError("Simulated checkout failure triggered! All changes rolled back.")

            conn.commit()
            return True, "Order placed successfully! Inventory updated and cart cleared."
        except Exception as err:
            conn.rollback()
            return False, f"Transaction rolled back: {err}"
        finally:
            cur.close()
            conn.close()

    #ORDERS AND STORE ADMIN REPORTS

    #Queries the vPastOrders view to retrieve a buyer's order history, optionally filtered by BuyerID.
    def get_past_orders(self, buyer_id=None):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT
                    OrderID,
                    BuyerName,
                    BookName,
                    AuthorName,
                    Genre,
                    StoreName,
                    BookQuantity,
                    UnitPrice,
                    LineTotal
                FROM vPastOrders
            """
            params = ()
            if buyer_id is not None:
                query += " WHERE BuyerID = %s"
                params = (buyer_id,)
            query += " ORDER BY OrderID DESC;"
            cur.execute(query, params)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    # Aggregates total orders, books purchased, and total spend per buyer for admin reporting.
    def get_buyer_spending_summary(self):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT
                    b.BuyerID,
                    b.BuyerName,
                    COUNT(o.OrderID) AS TotalOrders,
                    COALESCE(SUM(o.BookQuantity), 0) AS TotalBooks,
                    COALESCE(SUM(o.BookQuantity * i.Price), 0) AS TotalSpent,
                    CASE WHEN b.IsActive = 1 THEN 'Active' ELSE 'Inactive' END AS AccountStatus
                FROM buyer AS b
                LEFT JOIN orders AS o ON o.BuyerID = b.BuyerID
                LEFT JOIN inventory AS i ON i.BookID = o.BookID AND i.StoreID = o.StoreID
                GROUP BY b.BuyerID, b.BuyerName, b.IsActive
                ORDER BY b.BuyerID ASC;
            """
            cur.execute(query)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    #Soft-deletes or restores a buyer account by toggling IsActive.
    def set_buyer_active_status(self, buyer_id, is_active):
        
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            status_val = 1 if is_active else 0
            cur.execute(
                "UPDATE buyer SET IsActive = %s WHERE BuyerID = %s;",
                (status_val, buyer_id),
            )
            conn.commit()
            if is_active:
                return True, f"Buyer #{buyer_id} account restored."
            return True, f"Buyer #{buyer_id} account deactivated."
        except Error as err:
            conn.rollback()
            return False, str(err)
        finally:
            cur.close()
            conn.close()

    #Queries the vStoreInventory view for store management.
    def get_store_inventory(self, store_id=None):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT
                    InventoryID,
                    StoreName,
                    BookName,
                    AuthorName,
                    Genre,
                    Price,
                    Quantity
                FROM vStoreInventory
                WHERE IsActive = 1
            """
            params = ()
            if store_id is not None:
                query += " AND StoreID = %s"
                params = (store_id,)
            query += " ORDER BY StoreName ASC, BookName ASC;"
            cur.execute(query, params)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    #Aggregates distinct titles, average book price, and total stock per store.
    def get_store_inventory_summary(self, store_id=None):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            query = """
                SELECT
                    s.StoreName,
                    COUNT(DISTINCT i.BookID) AS TotalTitles,
                    COALESCE(AVG(i.Price), 0) AS AverageBookPrice,
                    COALESCE(SUM(i.Quantity), 0) AS TotalBooks
                FROM store AS s
                LEFT JOIN inventory AS i ON i.StoreID = s.StoreID AND i.IsActive = 1
            """
            params = ()
            if store_id is not None:
                query += " WHERE s.StoreID = %s"
                params = (store_id,)
            query += " GROUP BY s.StoreID, s.StoreName ORDER BY s.StoreName ASC;"
            cur.execute(query, params)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    #Fetches lists of authors and stores for populating admin form dropdowns.
    def get_authors_and_stores(self):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT AuthorID, AuthorName FROM author ORDER BY AuthorName ASC;")
            authors = cur.fetchall()
            cur.execute("SELECT StoreID, StoreName FROM store ORDER BY StoreName ASC;")
            stores = cur.fetchall()
            return authors, stores
        finally:
            cur.close()
            conn.close()


    #Updates the retail price and stock quantity for a store inventory record.
    def update_inventory_record(self, inventory_id, price, quantity):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "UPDATE inventory SET Price = %s, Quantity = %s WHERE InventoryID = %s;",
                (price, quantity, inventory_id),
            )
            conn.commit()
            return True, f"Inventory #{inventory_id} updated."
        except Error as err:
            conn.rollback()
            return False, str(err)
        finally:
            cur.close()
            conn.close()

    #Inserts a new author into the database (or returns existing AuthorID) using get_connection().
    def create_author(self, author_name, dob=None, gender=None, genre=None, net_worth=None, nationality=None):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            clean_name = author_name.strip()
            cur.execute("SELECT AuthorID FROM author WHERE LOWER(AuthorName) = LOWER(%s) LIMIT 1;", (clean_name,))
            row = cur.fetchone()
            if row:
                return row[0]

            cur.execute("SHOW COLUMNS FROM author;")
            cols = {r[0] for r in cur.fetchall()}

            insert_cols = ["AuthorName"]
            insert_vals = [clean_name]
            optional_map = {
                "DOB": dob or None,
                "Gender": gender or None,
                "Genre": genre or None,
                "NetWorth": net_worth if net_worth not in ("", None) else None,
                "Nationality": nationality or None,
            }
            for col_name, val in optional_map.items():
                if col_name in cols and val is not None:
                    insert_cols.append(col_name)
                    insert_vals.append(val)

            placeholders = ", ".join(["%s"] * len(insert_cols))
            col_list = ", ".join(insert_cols)
            cur.execute(f"INSERT INTO author ({col_list}) VALUES ({placeholders});", tuple(insert_vals))
            new_id = cur.lastrowid
            conn.commit()
            return new_id
        except Error:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    #Inserts a new book and links it to a store's inventory in a single transaction.
    def create_book_and_inventory(self, book_name, author_id, genre, publisher, release_date, store_id, price, quantity):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            conn.start_transaction()
            cur.execute(
                """
                INSERT INTO book (BookName, AuthorID, Genre, Publisher, ReleaseDate)
                VALUES (%s, %s, %s, %s, %s);
                """,
                (book_name, author_id, genre, publisher, release_date),
            )
            book_id = cur.lastrowid

            cur.execute(
                """
                INSERT INTO inventory (BookID, StoreID, Price, Quantity, IsActive)
                VALUES (%s, %s, %s, %s, 1);
                """,
                (book_id, store_id, price, quantity),
            )
            conn.commit()
            return True, f"Added '{book_name}' to store inventory."
        except Error as err:
            conn.rollback()
            return False, str(err)
        finally:
            cur.close()
            conn.close()

    #Exports either customer order history or store inventory data to a CSV file.
    def export_report_csv(self, report_type, filepath):
        conn = self.get_connection()
        cur = conn.cursor()
        try:
            if report_type == "customers":
                query = """
                    SELECT
                        OrderID,
                        BuyerName,
                        BookName,
                        StoreName,
                        BookQuantity,
                        UnitPrice,
                        LineTotal
                    FROM vPastOrders
                    ORDER BY OrderID DESC;
                """
                headers = ["OrderID", "BuyerName", "BookName", "StoreName", "BookQuantity", "UnitPrice", "LineTotal"]
            else:
                query = """
                    SELECT
                        StoreID,
                        StoreName,
                        InventoryID,
                        BookName,
                        Price,
                        Quantity
                    FROM vStoreInventory
                    WHERE IsActive = 1
                    ORDER BY StoreName ASC, BookName ASC;
                """
                headers = ["StoreID", "StoreName", "InventoryID", "BookName", "Price", "Quantity"]

            cur.execute(query)
            rows = cur.fetchall()

            #Open the output CSV file and write the headers and rows using the csv module.
            with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(headers)
                writer.writerows(rows)

            return True, f"Exported {len(rows)} rows to {filepath}."
        except Exception as err:
            return False, str(err)
        finally:
            cur.close()
            conn.close()
