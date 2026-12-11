"""
interface.py
CPSC 408 Final Project - Girard's Bookstore
Tkinter desktop interface for browsing books, managing shopping carts,
placing orders, and administering store inventory.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from operations import BookstoreDB

BG_CREAM = "#F5F0E8"
BG_PANEL = "#EFE7DA"
HEADER_GREEN = "#ACE2B0"
DARK_GREEN = "#1B4332"
BROWN_PRIMARY = "#4B3025"
BROWN_ACCENT = "#8B5E3C"
NAV_BG = "#2D3A3A"

# Main application class that manages the Tkinter GUI and interactions with the BookstoreDB.
class BookstoreApp:

    # Initialization and Setup
    def __init__(self, root):
        self.root = root
        self.root.title("Girard's Bookstore Management System")
        self.root.geometry("1120x740")
        self.root.minsize(1000, 660)
        self.root.configure(bg=BG_CREAM)

        self.db = BookstoreDB()
        self.current_buyer = None
        self.current_store = None
        self.quick_inventory_map = {}
        self.author_id_map = {}
        self.store_id_map = {}
        self.catalog_meta = {}

        self._configure_styles()
        self._build_header_and_nav()

        self.container = tk.Frame(self.root, bg=BG_CREAM)
        self.container.pack(fill="both", expand=True, padx=16, pady=12)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pages = {}
        self._build_login_page()
        self._build_search_page()
        self._build_cart_page()
        self._build_checkout_page()
        self._build_admin_reports_page()

        self.show_page("login")


    # Styling & Layout Helpers
    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        frame_styles = {
            "Panel": (BG_PANEL, BROWN_PRIMARY, 11),
            "PanelGreen": (BG_PANEL, DARK_GREEN, 11),
            "PanelAccent": (BG_PANEL, BROWN_ACCENT, 11),
            "PanelBlack": (BG_PANEL, "black", 10),
            "Cream": (BG_CREAM, "black", 10),
        }
        for name, (bg, fg, size) in frame_styles.items():
            style.configure(f"{name}.TLabelframe", background=bg, bordercolor="#C8BFA8", relief="groove")
            style.configure(f"{name}.TLabelframe.Label", background=bg, foreground=fg, font=("Arial", size, "bold"))

        for prefix, bg in [("Panel", BG_PANEL), ("Cream", BG_CREAM)]:
            style.configure(f"{prefix}.TCheckbutton", background=bg, foreground="black", focusthickness=0)
            style.map(f"{prefix}.TCheckbutton", background=[("active", bg)])

        style.configure("TEntry", fieldbackground="white", foreground="black", padding=(4, 3))
        style.configure("Treeview", rowheight=26, font=("Arial", 10), background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#D8CFC0", foreground="black")
        style.configure("TCombobox", fieldbackground="white", background="#D8CFC0", foreground="black")

    # Reusable widget creation methods for consistent styling and layout
    # Create a labeled frame with text, background, foreground, font, and padding
    def _make_labelframe(self, parent, text, bg=BG_PANEL, fg=BROWN_PRIMARY, font=("Arial", 11, "bold"), padx=10, pady=8):
        return tk.LabelFrame(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=font,
            padx=padx,
            pady=pady,
            relief="groove",
            bd=2,
            highlightbackground="#C8BFA8",
            highlightcolor="#C8BFA8",
            highlightthickness=1,
        )

    # Function to create a label and pack it into the parent widget when pack_kw is provided
    def _make_label(self, parent, text, bg=BG_PANEL, fg="black", font=("Arial", 10), justify="left", **pack_kw):
        lbl = tk.Label(parent, text=text, bg=bg, fg=fg, font=font, justify=justify)
        if pack_kw:
            lbl.pack(**pack_kw)
        return lbl

    # Make a text entry field with a horizontal or vertical layout, default text, and padding
    def _make_entry(self, parent, label_text, default="", width=None, side=None, pad=(0, 6), bg=BG_PANEL):
        if side:
            self._make_label(parent, label_text, bg=bg, side="left")
            entry = ttk.Entry(parent, width=width, font=("Arial", 10))
            entry.pack(side="left", padx=pad)
        else:
            self._make_label(parent, label_text, bg=bg, anchor="w")
            entry = ttk.Entry(parent, font=("Arial", 10))
            entry.pack(fill="x", pady=pad)

        if default:
            entry.insert(0, default)
        return entry

    # Make a combo box with a horizontal or vertical layout, default value, and padding
    def _make_combo(self, parent, label_text, values=(), default="", width=None, side=None, pad=(0, 6), bg=BG_PANEL, state="readonly"):
        if side:
            self._make_label(parent, label_text, bg=bg, side="left")
            combo = ttk.Combobox(parent, values=values, width=width, state=state)
            combo.pack(side="left", padx=pad)
        else:
            self._make_label(parent, label_text, bg=bg, anchor="w")
            combo = ttk.Combobox(parent, values=values, state=state)
            combo.pack(fill="x", pady=pad)

        if default:
            combo.set(default)
        return combo

    # Make a treeview widget from column id, heading, and width specifications
    def _make_tree(self, parent, columns_spec, height=8, scrollbar=False, **pack_kw):
        col_ids = [col[0] for col in columns_spec]
        tree = ttk.Treeview(parent, columns=col_ids, show="headings", height=height)
        for col_id, heading, width in columns_spec:
            tree.heading(col_id, text=heading)
            tree.column(col_id, width=width)

        # If scrollbar is true, create a vertical scrollbar and link it to the treeview
        if scrollbar:
            tree.pack(side="left", fill="both", expand=True)
            sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y")
        else:
            pack_options = pack_kw if pack_kw else {"fill": "both", "expand": True}
            tree.pack(**pack_options)
        return tree

    # Make a button with text, command, background color, font, and padding
    def _make_button(self, parent, text, command, bg=BROWN_PRIMARY, font=("Arial", 10, "bold"), **pack_kw):
        btn = tk.Button(parent, text=text, command=command, bg=bg, fg="white", font=font, cursor="hand2")
        btn.pack(**pack_kw)
        return btn

    # Build the title bar and navigation bar with buttons for each page and a status label for database connection and login state
    def _build_header_and_nav(self):
        header = tk.Frame(self.root, bg=HEADER_GREEN)
        header.pack(fill="x")

        self._make_label(
            header,
            "GIRARD'S BOOKSTORE",
            bg=HEADER_GREEN,
            fg=DARK_GREEN,
            font=("Georgia", 22, "bold"),
            side="left",
            padx=20,
            pady=16,
        )

        status_box = tk.Frame(header, bg=HEADER_GREEN)
        status_box.pack(side="right", padx=20, pady=12)

        # Check the database connection and display the status message in the right corner
        connected, status_msg = self.db.test_connection()
        status_color = DARK_GREEN if connected else "#9B1C1C"
        self._make_label(
            status_box,
            status_msg,
            bg=HEADER_GREEN,
            fg=status_color,
            font=("Arial", 10, "bold"),
            justify="right",
            anchor="e",
            pady=(0, 3),
        )
        self.session_lbl = self._make_label(
            status_box,
            "Not logged in (Guest)",
            bg=HEADER_GREEN,
            fg="#1F2937",
            font=("Arial", 11, "bold"),
            justify="right",
            anchor="e",
        )

        nav = tk.Frame(self.root, bg=NAV_BG, height=40)
        nav.pack(fill="x")
        self.nav_buttons = {}

        nav_items = [
            ("login", "1. Login"),
            ("search", "2. Search & Books"),
            ("cart", "3. Cart"),
            ("checkout", "4. Checkout"),
            ("admin", "5. Orders, Store Admin & Reports"),
        ]
        # Create navigation buttons for each page and store it so each button can open its own page
        for key, label in nav_items:
            btn = tk.Button(
                nav,
                text=label,
                command=lambda page_key=key: self.show_page(page_key),
                bg=NAV_BG,
                fg="white",
                activebackground=BROWN_PRIMARY,
                activeforeground="white",
                relief="flat",
                font=("Arial", 10, "bold"),
                padx=16,
                pady=8,
                cursor="hand2",
            )
            btn.pack(side="left")
            self.nav_buttons[key] = btn

        tk.Button(
            nav,
            text="Quit",
            command=self.root.destroy,
            bg="#7F1D1D",
            fg="white",
            relief="flat",
            font=("Arial", 10, "bold"),
            padx=14,
            pady=8,
            cursor="hand2",
        ).pack(side="right")

    # Updates the top-right status label and role-specific navigation tabs
    def update_session_banner(self):
        if self.current_buyer:
            name = self.current_buyer["BuyerName"]
            buyer_id = self.current_buyer["BuyerID"]
            self.session_lbl.config(text=f"Logged in: {name} (Buyer #{buyer_id})")
            self.nav_buttons["admin"].config(text="5. Orders & Account")
        elif self.current_store:
            name = self.current_store["StoreName"]
            store_id = self.current_store["StoreID"]
            self.session_lbl.config(text=f"Logged in: {name} (Store #{store_id})")
            self.nav_buttons["admin"].config(text="5. Orders, Store Admin & Reports")
        else:
            self.session_lbl.config(text="Not logged in (Guest)")
            self.nav_buttons["admin"].config(text="5. Orders & Account")

    # Switches the visible page in the main container and refreshes any content for that page
    def show_page(self, key):
        for nav_key, btn in self.nav_buttons.items():
            btn.config(bg=BROWN_PRIMARY if nav_key == key else NAV_BG)

        if key == "login":
            self.refresh_sample_accounts()
        elif key == "search":
            self.refresh_filter_dropdowns()
            self.run_book_search()
        elif key == "cart":
            self.refresh_cart_page()
        elif key == "checkout":
            self.refresh_checkout_page()
        elif key == "admin":
            self.refresh_orders_tab()
            self.refresh_store_admin_tab()

        self.pages[key].tkraise()


    # Page 1: Login & Buyer Registration

    # Builds the login page with sections for buyer login, buyer registration, store partner login, and sample accounts table
    def _build_login_page(self):
        page = tk.Frame(self.container, bg=BG_CREAM)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["login"] = page

        self._make_label(
            page,
            "Account Login & Buyer Registration",
            bg=BG_CREAM,
            fg=DARK_GREEN,
            font=("Georgia", 16, "bold"),
            anchor="w",
            pady=(0, 10),
        )

        cards = tk.Frame(page, bg=BG_CREAM)
        cards.pack(fill="x", pady=(0, 14))
        # Give all three login/registration cards the same column weight
        for col in range(3):
            cards.grid_columnconfigure(col, weight=1, uniform="login")

        buyer_card = self._make_labelframe(cards, " Buyer Account Login ", bg=BG_PANEL, fg=BROWN_PRIMARY, font=("Arial", 11, "bold"), padx=14, pady=10)
        buyer_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.buyer_login_id = self._make_entry(buyer_card, "Buyer Name or ID:", "Alice Johnson", pad=(2, 8))
        self.buyer_login_phone = self._make_entry(buyer_card, "Phone Number:", "415-555-0211", pad=(2, 12))
        self._make_button(buyer_card, "Login as Buyer", self.handle_buyer_login, bg=BROWN_PRIMARY, fill="x", ipady=3)

        reg_card = self._make_labelframe(cards, " Create New Buyer Account ", bg=BG_PANEL, fg=BROWN_PRIMARY, font=("Arial", 11, "bold"), padx=14, pady=10)
        reg_card.grid(row=0, column=1, sticky="nsew", padx=8)
        self.reg_name = self._make_entry(reg_card, "Full Name:", pad=(2, 6))
        self.reg_phone = self._make_entry(reg_card, "Phone Number:", pad=(2, 6))
        self.reg_address = self._make_entry(reg_card, "Shipping Address:", pad=(2, 6))
        self.reg_payment = self._make_combo(
            reg_card,
            "Payment Method:",
            ["Credit", "Debit", "Apple Pay"],
            "Credit",
            pad=(2, 10),
        )
        self._make_button(reg_card, "Register & Sign In", self.handle_buyer_register, bg=DARK_GREEN, fill="x", ipady=3)

        store_card = self._make_labelframe(cards, " Store Partner Login ", bg=BG_PANEL, fg=BROWN_PRIMARY, font=("Arial", 11, "bold"), padx=14, pady=10)
        store_card.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
        self.store_login_id = self._make_entry(store_card, "Store Name or ID:", "City Lights Books", pad=(2, 8))
        self.store_login_phone = self._make_entry(store_card, "Store Phone Number:", "415-555-0101", pad=(2, 12))
        self._make_button(store_card, "Login as Store Partner", self.handle_store_login, bg=BROWN_ACCENT, fill="x", ipady=3)

        sample_box = self._make_labelframe(
            page,
            " Active Sample Accounts (Double-click a row to auto-fill login) ",
            bg=BG_CREAM,
            fg="black",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=8,
        )
        sample_box.pack(fill="both", expand=True)

        self.sample_tree = self._make_tree(
            sample_box,
            [
                ("AccountType", "Account Type", 110),
                ("ID", "ID", 60),
                ("Name", "Name", 200),
                ("PhoneNumber", "Phone Number", 130),
                ("Details", "Details", 420),
            ],
        )
        # Double-clicking a row in the sample accounts table will fill the login fields for that account
        self.sample_tree.bind("<Double-1>", self._autofill_from_sample)

    # Refreshes the sample accounts table by clearing existing rows and getting new data from the database
    def refresh_sample_accounts(self):
        try:
            self.sample_tree.delete(*self.sample_tree.get_children())
            for row in self.db.get_sample_accounts():
                self.sample_tree.insert("", "end", values=row)
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

    # Copy the selected account name and phone into the matching login form
    def _autofill_from_sample(self, _event):
        selected = self.sample_tree.selection()
        if not selected:
            return

        acct_type, _acct_id, name, phone, _details = self.sample_tree.item(selected[0], "values")
        if acct_type == "Buyer":
            self.buyer_login_id.delete(0, tk.END)
            self.buyer_login_id.insert(0, name)
            self.buyer_login_phone.delete(0, tk.END)
            self.buyer_login_phone.insert(0, phone)
        else:
            self.store_login_id.delete(0, tk.END)
            self.store_login_id.insert(0, name)
            self.store_login_phone.delete(0, tk.END)
            self.store_login_phone.insert(0, phone)

    # Handles buyer login by checking name, ID, or phone against the database and updating the session state
    def handle_buyer_login(self):
        try:
            buyer = self.db.login_buyer(self.buyer_login_id.get(), self.buyer_login_phone.get())
            if not buyer:
                messagebox.showerror("Login Failed", "No active buyer account found with those credentials.")
                return
            self.current_buyer = buyer
            self.current_store = None
            self.update_session_banner()
            self.show_page("search")
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

    # Handles buyer registration by validating input and creating a new buyer account
    def handle_buyer_register(self):
        name = self.reg_name.get().strip()
        phone = self.reg_phone.get().strip()
        address = self.reg_address.get().strip()
        payment = self.reg_payment.get().strip()

        if not name or not phone or not address:
            messagebox.showwarning("Missing Fields", "Please fill in Name, Phone Number, and Shipping Address.")
            return

        ok, msg, buyer = self.db.register_buyer(name, phone, address, payment)
        if ok and buyer:
            self.current_buyer = buyer
            self.current_store = None
            self.update_session_banner()
            self.reg_name.delete(0, tk.END)
            self.reg_phone.delete(0, tk.END)
            self.reg_address.delete(0, tk.END)
            messagebox.showinfo("Registered", msg)
            self.show_page("search")
        else:
            messagebox.showerror("Registration Error", msg)

    # Handles store login by checking ID and phone with the database and updating the session state
    def handle_store_login(self):
        try:
            store = self.db.login_store(self.store_login_id.get(), self.store_login_phone.get())
            if not store:
                messagebox.showerror("Login Failed", "No matching store found.")
                return
            self.current_store = store
            self.current_buyer = None
            self.update_session_banner()
            self.show_page("admin")
            self.admin_notebook.select(self.store_tab)
        except Exception as err:
            messagebox.showerror("Database Error", str(err))


    # Page 2: Search & Catalog

    # Build the search page with filters, catalog table, and action buttons for viewing details and adding to cart
    def _build_search_page(self):
        page = tk.Frame(self.container, bg=BG_CREAM)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["search"] = page

        filter_box = self._make_labelframe(page, " Search & Filter Catalog ", bg=BG_PANEL, fg=DARK_GREEN, font=("Arial", 11, "bold"), padx=12, pady=8)
        filter_box.pack(fill="x", pady=(0, 10))

        row1 = tk.Frame(filter_box, bg=BG_PANEL)
        row1.pack(fill="x", pady=3)
        self.search_keyword = self._make_entry(row1, "Keyword:", width=26, side="left", pad=(6, 16))
        # Pressing enter will trigger the search function
        self.search_keyword.bind("<Return>", lambda _e: self.run_book_search())
        self.genre_combo = self._make_combo(row1, "Genre:", default="All", width=15, side="left", pad=(6, 16))
        self.author_combo = self._make_combo(row1, "Author:", default="All", width=20, side="left", pad=(6, 0))

        row2 = tk.Frame(filter_box, bg=BG_PANEL)
        row2.pack(fill="x", pady=(6, 2))
        self.store_combo = self._make_combo(row2, "Store Location:", default="All", width=22, side="left", pad=(6, 16))

        self.never_ordered_only = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            row2,
            text="Never Ordered Books Only",
            variable=self.never_ordered_only,
            style="Panel.TCheckbutton",
        ).pack(side="left", padx=(0, 16))

        self._make_button(row2, "Search", self.run_book_search, bg=BROWN_ACCENT, side="left", padx=4)
        self._make_button(row2, "Reset Filters", self.reset_book_filters, bg="#6B7280", font=("Arial", 10), side="left", padx=4)

        table_frame = tk.Frame(page, bg=BG_CREAM)
        table_frame.pack(fill="both", expand=True)

        # Show the catalog table with columns for book title, author, genre, store location, and price
        self.catalog_tree = self._make_tree(
            table_frame,
            [
                ("BookName", "Book Title", 270),
                ("AuthorName", "Author", 200),
                ("Genre", "Genre", 130),
                ("StoreName", "Store Location", 230),
                ("Price", "Price", 110),
            ],
            scrollbar=True,
        )

        # Info bar for viewing additional Book, Author, and Store details
        info_bar = tk.Frame(page, bg=BG_CREAM)
        info_bar.pack(fill="x", pady=(8, 0))
        self._make_label(info_bar, "Inspect Selected Row:", bg=BG_CREAM, font=("Arial", 9, "bold"), side="left", padx=(0, 8))
        self._make_button(
            info_bar,
            "Book Info",
            self.handle_view_book_info,
            bg="#4B5563",
            font=("Arial", 9, "bold"),
            side="left",
            padx=4,
        )
        self._make_button(
            info_bar,
            "Author Info",
            self.handle_view_author_info,
            bg="#4B5563",
            font=("Arial", 9, "bold"),
            side="left",
            padx=4,
        )
        self._make_button(
            info_bar,
            "Store Hours & Info",
            self.handle_view_store_info,
            bg="#4B5563",
            font=("Arial", 9, "bold"),
            side="left",
            padx=4,
        )

        action_bar = tk.Frame(page, bg=BG_PANEL, padx=12, pady=10)
        action_bar.pack(fill="x", pady=(8, 0))
        self.catalog_qty_entry = self._make_entry(action_bar, "Quantity:", "1", width=8, side="left", pad=(6, 14))
        self._make_button(action_bar, "+ Add Selected to Cart", self.handle_add_selected_to_cart, bg=BROWN_PRIMARY, side="left", padx=4)
        self._make_button(action_bar, "View My Cart ->", lambda: self.show_page("cart"), bg=DARK_GREEN, side="right")

    # Reload the filter dropdowns with the latest genres, authors, and store locations from the database
    def refresh_filter_dropdowns(self):
        try:
            options = self.db.get_filter_options()
            self.genre_combo["values"] = options["genres"]
            self.author_combo["values"] = options["authors"]
            self.store_combo["values"] = options["stores"]
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

    # Reset all search filters to their default values
    def reset_book_filters(self):
        self.search_keyword.delete(0, tk.END)
        self.genre_combo.set("All")
        self.author_combo.set("All")
        self.store_combo.set("All")
        self.never_ordered_only.set(False)
        self.run_book_search()

    # Run a book search with the current filter values and populate the catalog table with results
    def run_book_search(self):
        try:
            rows = self.db.search_books(
                search_text=self.search_keyword.get(),
                genre=self.genre_combo.get(),
                author=self.author_combo.get(),
                store=self.store_combo.get(),
                never_ordered_only=self.never_ordered_only.get(),
            )
            self.catalog_tree.delete(*self.catalog_tree.get_children())
            self.catalog_meta = {}
            # For each row in the search results, format the price and store the book, author, and store IDs in a metadata dictionary for later use
            for row in rows:
                # Use inventory ID as the unique identifier because one book can be sold at multiple stores with different prices
                inv_id = str(row[0])
                price_str = f"${float(row[6]):.2f}"
                self.catalog_meta[inv_id] = {
                    "book_id": row[8],
                    "author_id": row[9],
                    "store_id": row[10],
                }
                self.catalog_tree.insert("", "end", iid=inv_id, values=(row[1], row[2], row[3], row[5], price_str))
        except Exception as err:
            messagebox.showerror("Search Error", str(err))

    # Look up the metadata for the currently selected catalog row, or show a warning if no row is selected
    def _get_selected_catalog_meta(self):
        selected = self.catalog_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Select a book row from the catalog table first.")
            return None
        return self.catalog_meta.get(selected[0])

    # Displays a popup dialog so all book, author, and store details fit
    def _show_info_dialog(self, title, fields):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=BG_CREAM)
        win.transient(self.root)
        win.grab_set()
        win.resizable(True, True)

        header = tk.Frame(win, bg=HEADER_GREEN)
        header.pack(fill="x")
        self._make_label(
            header,
            title,
            bg=HEADER_GREEN,
            fg=DARK_GREEN,
            font=("Georgia", 15, "bold"),
            side="left",
            padx=20,
            pady=12,
        )

        body = tk.Frame(win, bg=BG_PANEL, padx=22, pady=18, relief="groove", bd=1)
        body.pack(fill="both", expand=True, padx=18, pady=(16, 12))
        body.grid_columnconfigure(1, weight=1)

        # For each field in the info dialog, create a label for the field name and a label for the field value
        for row_idx, (label, value) in enumerate(fields):
            tk.Label(
                body,
                text=f"{label}:",
                bg=BG_PANEL,
                fg=BROWN_PRIMARY,
                font=("Arial", 11, "bold"),
                anchor="w",
            ).grid(row=row_idx, column=0, sticky="nw", padx=(0, 18), pady=7)

            tk.Label(
                body,
                text=str(value) if value is not None else "N/A",
                bg=BG_PANEL,
                fg="#1F2937",
                font=("Arial", 11),
                anchor="w",
                justify="left",
                wraplength=420,
            ).grid(row=row_idx, column=1, sticky="nw", pady=7)

        btn_frame = tk.Frame(win, bg=BG_CREAM)
        btn_frame.pack(fill="x", padx=18, pady=(0, 16))
        ok_btn = self._make_button(
            btn_frame,
            "Close",
            win.destroy,
            bg=BROWN_PRIMARY,
            font=("Arial", 10, "bold"),
            side="right",
            ipadx=18,
            ipady=4,
        )
        ok_btn.focus_set()
        win.bind("<Return>", lambda _e: win.destroy())
        win.bind("<Escape>", lambda _e: win.destroy())

        # Let Tkinter compute the natural size of all widgets so nothing is ever clipped
        win.update_idletasks()
        width = max(620, win.winfo_reqwidth() + 30)
        height = max(360, win.winfo_reqheight() + 20)
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - width) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - height) // 2
        win.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")

    # Load and display the book, author, or store details for the currently selected catalog row
    def handle_view_book_info(self):
        meta = self._get_selected_catalog_meta()
        if not meta:
            return
        try:
            info = self.db.get_book_info(meta["book_id"])
            if not info:
                return
            self._show_info_dialog(
                "Book Details",
                [
                    ("Title", info["BookName"]),
                    ("Author", info["AuthorName"]),
                    ("Genre", info["Genre"]),
                    ("Publisher", info["Publisher"]),
                    ("Release Date", info["ReleaseDate"]),
                ],
            )
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

    # Load and display the author details for the selected catalog row
    def handle_view_author_info(self):
        meta = self._get_selected_catalog_meta()
        if not meta:
            return
        try:
            info = self.db.get_author_info(meta["author_id"])
            if not info:
                return
            net_worth = f"${float(info['NetWorth']):,.2f}" if info.get("NetWorth") is not None else "N/A"
            self._show_info_dialog(
                "Author Details",
                [
                    ("Author", info["AuthorName"]),
                    ("Date of Birth", info["DOB"]),
                    ("Gender", info["Gender"]),
                    ("Nationality", info["Nationality"]),
                    ("Estimated Net Worth", net_worth),
                ],
            )
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

    # Load and display the store details for the selected catalog row
    def handle_view_store_info(self):
        meta = self._get_selected_catalog_meta()
        if not meta:
            return
        try:
            info = self.db.get_store_info(meta["store_id"])
            if not info:
                return
            self._show_info_dialog(
                "Store Information & Hours",
                [
                    ("Store", info["StoreName"]),
                    ("Location", info["Location"]),
                    ("Phone", info["PhoneNumber"]),
                    ("Days Open", info["DaysOpen"]),
                    ("Hours", f"{info['OpenTime']} - {info['CloseTime']}"),
                ],
            )
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

    # Add the selected catalog item to the current buyer's shopping cart, or show a warning if the buyer is not logged in
    def handle_add_selected_to_cart(self):
        if not self.current_buyer:
            messagebox.showwarning("Login Required", "Please log in as a Buyer first.")
            self.show_page("login")
            return

        selected = self.catalog_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Select a book from the table first.")
            return

        try:
            qty = int(self.catalog_qty_entry.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Enter a positive whole number.")
            return

        # The selected table row ID is the inventory ID passed to the database
        ok, msg = self.db.add_to_cart(self.current_buyer["BuyerID"], int(selected[0]), qty)
        if ok:
            messagebox.showinfo("Cart Updated", msg)
        else:
            messagebox.showerror("Cart Error", msg)


    # Page 3: Shopping Cart

    # Build the shopping cart page with a quick add section, current cart items table, and action buttons for updating quantity, removing items, and going to checkout
    def _build_cart_page(self):
        page = tk.Frame(self.container, bg=BG_CREAM)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["cart"] = page

        quick_box = self._make_labelframe(page, " Quick Add Book to Cart ", bg=BG_PANEL, fg=DARK_GREEN, font=("Arial", 11, "bold"), padx=12, pady=8)
        quick_box.pack(fill="x", pady=(0, 10))
        self.cart_quick_combo = self._make_combo(quick_box, "Book & Store:", width=52, side="left", pad=(6, 12))
        self.cart_quick_qty = self._make_entry(quick_box, "Qty:", "1", width=6, side="left", pad=(4, 10))
        self._make_button(quick_box, "+ Add to Cart", self.handle_cart_quick_add, font=("Arial", 9, "bold"), side="left")

        cart_box = self._make_labelframe(page, " Current Shopping Cart Items ", bg=BG_CREAM, fg="black", font=("Arial", 10, "bold"), padx=10, pady=8)
        cart_box.pack(fill="both", expand=True)
        self.cart_tree = self._make_tree(
            cart_box,
            [
                ("StoreCartID", "Store Cart", 90),
                ("StoreName", "Store", 200),
                ("BuyerName", "Buyer", 145),
                ("BookName", "Book Title", 245),
                ("UnitPrice", "Unit Price", 95),
                ("CartQty", "Qty", 75),
                ("Subtotal", "Subtotal", 100),
            ],
        )
        # Action bar for updating quantity, removing items, and proceeding to checkout
        action_bar = tk.Frame(page, bg=BG_PANEL, padx=12, pady=10)
        action_bar.pack(fill="x", pady=(10, 0))
        self.cart_update_qty_entry = self._make_entry(action_bar, "New Qty:", "1", width=6, side="left", pad=(4, 8))
        self._make_button(action_bar, "Update Quantity", self.handle_update_cart_qty, bg=BROWN_ACCENT, side="left", padx=4)
        self._make_button(action_bar, "Remove Selected Item", self.handle_remove_cart_item, bg="#991B1B", side="left", padx=8)
        self._make_button(action_bar, "Proceed to Checkout ->", lambda: self.show_page("checkout"), bg=DARK_GREEN, side="right")

        # Display the current cart total and number of books in the top-right corner of the cart page
        self.cart_total_lbl = self._make_label(
            action_bar,
            "Cart Total: $0.00 (0 books)",
            bg=BG_PANEL,
            fg=DARK_GREEN,
            font=("Arial", 12, "bold"),
            justify="right",
            side="right",
            padx=18,
        )
    # Reload the quick add dropdown and the current cart items table with the latest data from the database
    def refresh_cart_page(self):
        try:
            self.quick_inventory_map = {}
            labels = []
            for inv_id, book_name, store_name, price, _qty in self.db.get_active_inventory_choices():
                label = f"{book_name} @ {store_name} (${float(price):.2f})"
                # Append the inventory ID to the label if there are multiple entries for the same book and store
                if label in self.quick_inventory_map:
                    label += f" [#{inv_id}]"
                self.quick_inventory_map[label] = inv_id
                labels.append(label)

            self.cart_quick_combo["values"] = labels
            if labels:
                self.cart_quick_combo.current(0)
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

        self.cart_tree.delete(*self.cart_tree.get_children())
        if not self.current_buyer:
            self.cart_total_lbl.config(text="Log in as a Buyer to view your cart")
            return

        try:
            store_carts = set()
            for row in self.db.get_cart_items(self.current_buyer["BuyerID"]):
                # Use the cart ID as the unique identifier for each row in the cart table
                cart_id = str(row[0])
                # If the store cart number is not provided, default to 1
                store_cart_num = row[9] if len(row) > 9 else 1
                store_carts.add(store_cart_num)
                self.cart_tree.insert(
                    "",
                    "end",
                    iid=cart_id,
                    values=(f"Cart #{store_cart_num}", row[3], row[1], row[2], f"${float(row[4]):.2f}", row[5], f"${float(row[7]):.2f}"),
                )
            total_books, total_cost = self.db.get_cart_summary(self.current_buyer["BuyerID"])
            cart_count_label = f" across {len(store_carts)} store cart{'s' if len(store_carts) != 1 else ''}" if store_carts else ""
            self.cart_total_lbl.config(text=f"Cart Total: ${float(total_cost):.2f} ({int(total_books)} books{cart_count_label})")
        except Exception as err:
            messagebox.showerror("Cart Error", str(err))

    # Handle the quick add to cart action by validating the selected book and quantity then updating the database
    def handle_cart_quick_add(self):
        if not self.current_buyer:
            messagebox.showwarning("Login Required", "Please log in as a Buyer first.")
            self.show_page("login")
            return

        label = self.cart_quick_combo.get()
        if label not in self.quick_inventory_map:
            return

        try:
            qty = int(self.cart_quick_qty.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Enter a positive integer.")
            return

        # Add the selected inventory item to the buyer's cart in the database and refresh the cart page
        ok, msg = self.db.add_to_cart(self.current_buyer["BuyerID"], self.quick_inventory_map[label], qty)
        if ok:
            self.refresh_cart_page()
        else:
            messagebox.showerror("Cannot Add", msg)

    # Handle updating the quantity of the selected cart item by validating the new quantity and updating the database
    def handle_update_cart_qty(self):
        selected = self.cart_tree.selection()
        if not selected:
            messagebox.showwarning("Select Item", "Select a cart row first.")
            return

        try:
            qty = int(self.cart_update_qty_entry.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Enter a positive integer.")
            return

        cart_id = int(selected[0])
        # Update the quantity of the selected cart item in the database and refresh the cart page
        ok, msg = self.db.update_cart_quantity(cart_id, qty)
        if ok:
            self.refresh_cart_page()
        else:
            messagebox.showerror("Update Error", msg)

    # Remove the selected cart item from the database and refresh the cart page
    def handle_remove_cart_item(self):
        selected = self.cart_tree.selection()
        if not selected:
            messagebox.showwarning("Select Item", "Select a cart row first.")
            return

        cart_id = int(selected[0])
        ok, msg = self.db.remove_cart_item(cart_id)
        if ok:
            self.refresh_cart_page()
        else:
            messagebox.showerror("Remove Error", msg)


    # Page 4: Checkout

    # Build the checkout page with an order summary table, buyer billing and delivery details, and order confirmation section
    def _build_checkout_page(self):
        page = tk.Frame(self.container, bg=BG_CREAM)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["checkout"] = page

        # Order Items summary table
        summary_box = self._make_labelframe(page, " Order Items Summary ", bg=BG_CREAM, fg="black", font=("Arial", 10, "bold"), padx=10, pady=8)
        summary_box.pack(fill="both", expand=True, pady=(0, 10))
        self.checkout_tree = self._make_tree(
            summary_box,
            [
                ("BookName", "Book Title", 240),
                ("AuthorName", "Author", 170),
                ("StoreName", "Store", 190),
                ("UnitPrice", "Unit Price", 95),
                ("OrderQty", "Order Qty", 90),
                ("LineTotal", "Line Total", 105),
            ],
            height=7,
        )
        # Split the checkout page into two sections with buyer billing and delivery details on the left, and order summary and confirmation on the right
        split = tk.Frame(page, bg=BG_CREAM)
        split.pack(fill="x")
        split.grid_columnconfigure(0, weight=1, uniform="checkout")
        split.grid_columnconfigure(1, weight=1, uniform="checkout")

        # Buyer Billing & Delivery Details
        billing_card = self._make_labelframe(split, " Buyer Billing & Delivery Details ", bg=BG_PANEL, fg=BROWN_PRIMARY, font=("Arial", 11, "bold"), padx=12, pady=10)
        billing_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.chk_buyer_lbl = self._make_label(billing_card, "Buyer: Not logged in", font=("Arial", 10, "bold"), anchor="w", pady=(0, 6))
        self.chk_address = self._make_entry(billing_card, "Delivery Address:", pad=(2, 6))
        self.chk_payment = self._make_combo(billing_card, "Payment Method:", ["Credit", "Debit", "Apple Pay"], pad=(2, 8))
        self._make_button(
            billing_card,
            "Save Updated Address / Payment",
            self.handle_update_buyer_checkout,
            bg=BROWN_ACCENT,
            font=("Arial", 9, "bold"),
            anchor="e",
        )
        # Checkout confirmation section with total books, order total, and place order button
        confirm_card = self._make_labelframe(split, " Order Summary & Confirmation ", bg=BG_PANEL, fg=DARK_GREEN, font=("Arial", 11, "bold"), padx=12, pady=10)
        confirm_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self.chk_books_lbl = self._make_label(confirm_card, "Total Books: 0", font=("Arial", 11, "bold"), anchor="w", pady=2)
        self.chk_total_lbl = self._make_label(confirm_card, "Order Total: $0.00", fg=DARK_GREEN, font=("Arial", 13, "bold"), anchor="w", pady=(2, 8))

        # Pass this checkbutton to checkout to test transaction rollback on failure
        self.sim_rollback = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            confirm_card,
            text="Simulate Checkout Failure (Test Rollback)",
            variable=self.sim_rollback,
            style="Panel.TCheckbutton",
        ).pack(anchor="w", pady=(0, 10))

        btn_row = tk.Frame(confirm_card, bg=BG_PANEL)
        btn_row.pack(fill="x")
        self._make_button(btn_row, "<- Back to Cart", lambda: self.show_page("cart"), bg="#6B7280", font=("Arial", 10), side="left")
        self._make_button(btn_row, "Place Order", self.handle_place_order, bg=DARK_GREEN, side="right")

    # Refresh the checkout page with the current buyer's cart items, total books, and order total
    def refresh_checkout_page(self):
        self.checkout_tree.delete(*self.checkout_tree.get_children())
        if not self.current_buyer:
            self.chk_buyer_lbl.config(text="Buyer: Please log in on Page 1 first.")
            self.chk_books_lbl.config(text="Total Books: 0")
            self.chk_total_lbl.config(text="Order Total: $0.00")
            return

        buyer = self.current_buyer
        self.chk_buyer_lbl.config(text=f"Buyer: {buyer['BuyerName']}  |  Phone: {buyer['PhoneNumber']}")
        self.chk_address.delete(0, tk.END)
        self.chk_address.insert(0, buyer["Address"])
        self.chk_payment.set(buyer["PaymentMethod"])

        # If no buyer is logged in, show a warning and clear the checkout table and totals
        try:
            for row in self.db.get_cart_items(buyer["BuyerID"]):
                self.checkout_tree.insert(
                    "",
                    "end",
                    values=(row[2], row[8], row[3], f"${float(row[4]):.2f}", row[5], f"${float(row[7]):.2f}"),
                )
            books, total = self.db.get_cart_summary(buyer["BuyerID"])
            self.chk_books_lbl.config(text=f"Total Books: {int(books)}")
            self.chk_total_lbl.config(text=f"Order Total: ${float(total):.2f}")
        except Exception as err:
            messagebox.showerror("Checkout Error", str(err))

    # Handle updating the buyer's delivery address and payment method during checkout
    def handle_update_buyer_checkout(self):
        if not self.current_buyer:
            messagebox.showwarning("Login Required", "Log in as a Buyer first.")
            return

        address = self.chk_address.get().strip()
        payment = self.chk_payment.get().strip()
        if not address:
            messagebox.showwarning("Invalid Address", "Delivery address cannot be empty.")
            return

        ok, msg = self.db.update_buyer_details(self.current_buyer["BuyerID"], address, payment)
        # If the update is successful, update the current buyer's details in the session state and show a confirmation message
        if ok:
            self.current_buyer["Address"] = address
            self.current_buyer["PaymentMethod"] = payment
            messagebox.showinfo("Updated", msg)
        else:
            messagebox.showerror("Error", msg)

    # Submit the buyer’s cart through the database checkout operation
    def handle_place_order(self):
        if not self.current_buyer:
            messagebox.showwarning("Login Required", "Log in as a Buyer first.")
            self.show_page("login")
            return

        ok, msg = self.db.checkout_order(self.current_buyer["BuyerID"], simulate_failure=self.sim_rollback.get())
        if ok:
            messagebox.showinfo("Order Complete", msg)
            # Show the admin page if the current user is a store employee, otherwise show the search page
            self.show_page("admin")
        else:
            messagebox.showerror("Checkout Failed", msg)
            self.refresh_checkout_page()


    # Page 5: Orders, Store Admin & CSV Reports

    # Build the admin reports page with tabs for past orders, customer accounts, and store inventory management
    def _build_admin_reports_page(self):
        page = tk.Frame(self.container, bg=BG_CREAM)
        page.grid(row=0, column=0, sticky="nsew")
        self.pages["admin"] = page

        self.admin_notebook = ttk.Notebook(page)
        self.admin_notebook.pack(fill="both", expand=True)

        # Tab 1: Past Orders & Customer Accounts
        orders_tab = tk.Frame(self.admin_notebook, bg=BG_CREAM, padx=8, pady=8)
        self.admin_notebook.add(orders_tab, text="Order History & Customer Accounts")

        top_bar = tk.Frame(orders_tab, bg=BG_CREAM)
        top_bar.pack(fill="x", pady=(0, 6))
        # The checkbutton triggers a refresh of the orders tab to show only the current buyer's orders if checked
        self.filter_my_orders = tk.BooleanVar(value=False)
        self.my_orders_chk = ttk.Checkbutton(
            top_bar,
            text="Show Only My Orders",
            variable=self.filter_my_orders,
            style="Cream.TCheckbutton",
            command=self.refresh_orders_tab,
        )
        self.my_orders_chk.pack(side="left")

        self.export_orders_btn = self._make_button(
            top_bar,
            "Export Customer & Order Report (.csv)",
            lambda: self.handle_export_csv("customers"),
            bg=DARK_GREEN,
            font=("Arial", 9, "bold"),
            side="right",
        )
        # Orders box with a treeview table showing completed orders with columns for order ID, buyer, book title, author, genre, store, quantity, unit price, and line total
        orders_box = self._make_labelframe(orders_tab, " Completed Orders ", bg=BG_CREAM, fg="black", font=("Arial", 10, "bold"), padx=6, pady=6)
        orders_box.pack(fill="both", expand=True, pady=(0, 8))
        self.past_orders_tree = self._make_tree(
            orders_box,
            [
                ("OrderID", "Order ID", 70),
                ("BuyerName", "Buyer", 130),
                ("BookName", "Book Title", 190),
                ("AuthorName", "Author", 140),
                ("Genre", "Genre", 95),
                ("StoreName", "Store", 155),
                ("Qty", "Qty", 55),
                ("UnitPrice", "Unit Price", 80),
                ("LineTotal", "Line Total", 85),
            ],
            height=6,
        )

        # Customer Spending Summary & Account Status box with a treeview table showing buyers with columns for buyer ID, name, total orders, total books purchased, total spent, and account status
        self.buyers_box = self._make_labelframe(orders_tab, " Customer Spending Summary & Account Status ", bg=BG_CREAM, fg="black", font=("Arial", 10, "bold"), padx=6, pady=6)
        self.buyers_box.pack(fill="x")
        self.buyer_agg_tree = self._make_tree(
            self.buyers_box,
            [
                ("BuyerID", "Buyer ID", 80),
                ("BuyerName", "Buyer Name", 210),
                ("TotalOrders", "Total Orders", 110),
                ("TotalBooks", "Total Books", 110),
                ("TotalSpent", "Total Spent", 120),
                ("AccountStatus", "Account Status", 130),
            ],
            height=5,
            fill="x",
        )

        self.user_bar = tk.Frame(self.buyers_box, bg=BG_CREAM)
        self.user_bar.pack(fill="x", pady=(6, 0))
        self._make_label(self.user_bar, "Select a Buyer row above:", bg=BG_CREAM, side="left", padx=(0, 8))
        self._make_button(
            self.user_bar,
            "Deactivate Account",
            lambda: self.handle_user_soft_delete(False),
            bg="#991B1B",
            font=("Arial", 9, "bold"),
            side="left",
            padx=4,
        )
        self._make_button(
            self.user_bar,
            "Restore Account",
            lambda: self.handle_user_soft_delete(True),
            bg=DARK_GREEN,
            font=("Arial", 9, "bold"),
            side="left",
            padx=4,
        )

        # Tab 2: Store Inventory Management (only shown for store partners)
        self.store_tab = tk.Frame(self.admin_notebook, bg=BG_CREAM, padx=8, pady=8)
        self.admin_notebook.add(self.store_tab, text="Store Inventory Management")

        store_top = tk.Frame(self.store_tab, bg=BG_CREAM)
        store_top.pack(fill="x", pady=(0, 6))
        self.store_scope_lbl = self._make_label(
            store_top,
            "Viewing: All Stores",
            bg=BG_CREAM,
            fg=DARK_GREEN,
            font=("Arial", 10, "bold"),
            side="left",
        )
        self._make_button(
            store_top,
            "Export Store Inventory Report (.csv)",
            lambda: self.handle_export_csv("inventory"),
            bg=DARK_GREEN,
            font=("Arial", 9, "bold"),
            side="right",
        )
        # Inventory table with a treeview showing inventory items with columns for inventory ID, store name, book title, author, genre, price, and quantity
        self.admin_inv_tree = self._make_tree(
            self.store_tab,
            [
                ("InvID", "Inv ID", 70),
                ("StoreName", "Store", 185),
                ("BookName", "Book Title", 225),
                ("AuthorName", "Author", 165),
                ("Genre", "Genre", 110),
                ("Price", "Price", 85),
                ("Quantity", "Quantity", 80),
            ],
            height=6,
            fill="both",
            expand=True,
            pady=(0, 6),
        )
        self.admin_inv_tree.bind("<<TreeviewSelect>>", self._on_admin_inv_select)

        # Summary table showing the total number of distinct book titles, average price, and total books in stock for the selected store
        summary_frame = self._make_labelframe(self.store_tab, " Store Inventory Summary ", bg=BG_CREAM, fg="black", font=("Arial", 10, "bold"), padx=6, pady=4)
        summary_frame.pack(fill="x", pady=(0, 8))
        self.store_summary_tree = self._make_tree(
            summary_frame,
            [
                ("StoreName", "Store Name", 280),
                ("TotalTitles", "Distinct Book Titles", 170),
                ("AvgPrice", "Average Book Price", 170),
                ("TotalBooks", "Total Books in Stock", 170),
            ],
            height=3,
            fill="x",
        )
        # Controls for updating inventory and adding new books to the store inventory
        self.inv_controls_frame = tk.Frame(self.store_tab, bg=BG_CREAM)
        self.inv_controls_frame.pack(fill="x")
        self.inv_controls_frame.grid_columnconfigure(0, weight=1)
        self.inv_controls_frame.grid_columnconfigure(1, weight=2)

        self.inv_readonly_lbl = self._make_label(
            self.store_tab,
            "Read-Only View: Log in as a Store Partner to update inventory or add new books.",
            bg=BG_PANEL,
            fg="#9B1C1C",
            font=("Arial", 10, "bold"),
            pady=8,
        )   
        # Update inventory section with entry fields for price and stock quantity, and a button to update the selected inventory item
        update_frame = self._make_labelframe(self.inv_controls_frame, " Update Selected Inventory ", bg=BG_PANEL, fg="black", font=("Arial", 10, "bold"), padx=10, pady=8)
        update_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        update_row = tk.Frame(update_frame, bg=BG_PANEL)
        update_row.pack(fill="x", pady=8)
        self.upd_price = self._make_entry(update_row, "Price ($):", width=8, side="left", pad=(4, 10))
        self.upd_qty = self._make_entry(update_row, "Stock:", width=7, side="left", pad=(4, 0))
        self._make_button(
            update_frame,
            "Update Price & Stock",
            self.handle_update_inventory,
            bg=BROWN_ACCENT,
            font=("Arial", 9, "bold"),
            fill="x",
            pady=(4, 4),
        )

        add_frame = self._make_labelframe(self.inv_controls_frame, " Add New Book to Store Inventory ", bg=BG_PANEL, fg="black", font=("Arial", 10, "bold"), padx=10, pady=8)
        add_frame.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # Add new book section with entry fields for title, author, genre, publisher, release date, store, price, and quantity, and a button to add the new book to the inventory
        f1 = tk.Frame(add_frame, bg=BG_PANEL)
        f1.pack(fill="x", pady=2)
        self.new_title = self._make_entry(f1, "Title:", width=20, side="left", pad=(4, 8))
        self.new_author = self._make_combo(f1, "Author:", width=18, side="left", pad=(4, 4), state="normal")
        self._make_button(
            f1,
            "+ New Author",
            self.handle_open_new_author_dialog,
            bg=BROWN_ACCENT,
            font=("Arial", 8, "bold"),
            side="left",
            padx=(2, 0),
        )
        # Additional entry fields for genre, publisher, release date, store, price, and quantity for the new book
        f2 = tk.Frame(add_frame, bg=BG_PANEL)
        f2.pack(fill="x", pady=2)
        self.new_genre = self._make_entry(f2, "Genre:", "Fiction", width=12, side="left", pad=(4, 8))
        self.new_pub = self._make_entry(f2, "Publisher:", "Penguin Books", width=15, side="left", pad=(4, 8))
        self.new_date = self._make_entry(f2, "Release:", "2024-01-15", width=11, side="left", pad=(4, 0))

        # Additional entry fields for store, price, and quantity for the new book
        f3 = tk.Frame(add_frame, bg=BG_PANEL)
        f3.pack(fill="x", pady=(4, 0))
        self.new_store = self._make_combo(f3, "Store:", width=20, side="left", pad=(4, 8))
        self.new_price = self._make_entry(f3, "Price ($):", "16.99", width=7, side="left", pad=(4, 8))
        self.new_qty = self._make_entry(f3, "Qty:", "10", width=6, side="left", pad=(4, 10))
        self._make_button(f3, "+ Add Inventory", self.handle_create_inventory, font=("Arial", 9, "bold"), side="right")

    # Refresh the orders tab with the latest past orders and customer spending summary from the database
    def refresh_orders_tab(self):
        try:
            is_store = self.current_store is not None
            is_buyer = self.current_buyer is not None

            if is_store:
                # Store Partner view: sees all customer orders, all buyer summaries, and account deactivation controls
                self.my_orders_chk.pack(side="left")
                self.export_orders_btn.pack(side="right")
                self.buyers_box.config(text=" Customer Spending Summary & Account Status ")
                self.buyers_box.pack(fill="x")
                self.user_bar.pack(fill="x", pady=(6, 0))
                buyer_id = None
            elif is_buyer:
                # Buyer view: strictly scoped to their own orders and own spending summary; cannot see or deactivate others
                self.my_orders_chk.pack_forget()
                self.export_orders_btn.pack_forget()
                self.buyers_box.config(text=" My Spending Summary & Account Status ")
                self.buyers_box.pack(fill="x")
                self.user_bar.pack_forget()
                buyer_id = self.current_buyer["BuyerID"]
            else:
                # Guest view: hide customer order history & accounts
                self.my_orders_chk.pack_forget()
                self.export_orders_btn.pack_forget()
                self.past_orders_tree.delete(*self.past_orders_tree.get_children())
                self.buyer_agg_tree.delete(*self.buyer_agg_tree.get_children())
                self.buyers_box.pack_forget()
                return

            self.past_orders_tree.delete(*self.past_orders_tree.get_children())
            # A buyer ID of None means show all orders, otherwise filter to the current buyer's orders
            for row in self.db.get_past_orders(buyer_id):
                self.past_orders_tree.insert(
                    "",
                    "end",
                    values=(*row[:7], f"${float(row[7]):.2f}", f"${float(row[8]):.2f}"),
                )

            self.buyer_agg_tree.delete(*self.buyer_agg_tree.get_children())
            for row in self.db.get_buyer_spending_summary():
                # Show a buyer only their own summary
                if is_buyer and row[0] != buyer_id:
                    continue
                self.buyer_agg_tree.insert(
                    "",
                    "end",
                    values=(*row[:4], f"${float(row[4]):.2f}", row[5]),
                )
        except Exception as err:
            messagebox.showerror("Orders Error", str(err))

    # Handle deactivating or restoring a buyer account by updating the database and refreshing the orders tab
    def handle_user_soft_delete(self, restore):
        if not self.current_store:
            messagebox.showwarning("Store Partner Required", "Only Store Partners can deactivate or restore accounts.")
            return

        selected = self.buyer_agg_tree.selection()
        if not selected:
            messagebox.showwarning("Select Buyer", "Select a Buyer row in the summary table first.")
            return

        buyer_id = int(self.buyer_agg_tree.item(selected[0], "values")[0])
        # Toggle the active flag on the existing buyer record
        ok, msg = self.db.set_buyer_active_status(buyer_id, restore)
        if ok:
            if not restore and self.current_buyer and self.current_buyer["BuyerID"] == buyer_id:
                self.current_buyer = None
                self.update_session_banner()
            messagebox.showinfo("Account Updated", msg)
            self.refresh_orders_tab()
        else:
            messagebox.showerror("Error", msg)

    # Show or hide the store inventory management tab based on whether the current user is a store partner and refresh the inventory and summary tables with the latest data
    def refresh_store_admin_tab(self):
        if self.current_store:
            if str(self.store_tab) not in self.admin_notebook.tabs():
                self.admin_notebook.add(self.store_tab, text="Store Inventory Management")
            self.inv_readonly_lbl.pack_forget()
            self.inv_controls_frame.pack(fill="x")
        else:
            if str(self.store_tab) in self.admin_notebook.tabs():
                self.admin_notebook.hide(self.store_tab)
            return

        try:
            store_id = self.current_store["StoreID"] if self.current_store else None
            scope_name = self.current_store["StoreName"] if self.current_store else "All Stores"
            self.store_scope_lbl.config(text=f"Viewing: {scope_name}")

            self.admin_inv_tree.delete(*self.admin_inv_tree.get_children())
            for row in self.db.get_store_inventory(store_id=store_id):
                self.admin_inv_tree.insert("", "end", values=(*row[:5], f"${float(row[5]):.2f}", row[6]))

            self.store_summary_tree.delete(*self.store_summary_tree.get_children())
            for row in self.db.get_store_inventory_summary(store_id=store_id):
                self.store_summary_tree.insert(
                    "",
                    "end",
                    values=(row[0], row[1], f"${float(row[2]):.2f}", int(row[3])),
                )
            # Populate the author and store dropdowns with the latest data from the database
            authors, stores = self.db.get_authors_and_stores()
            self.author_id_map = {f"{a[0]} - {a[1]}": a[0] for a in authors}
            self.store_id_map = {f"{s[0]} - {s[1]}": s[0] for s in stores}

            self.new_author["values"] = list(self.author_id_map.keys())
            self.new_store["values"] = list(self.store_id_map.keys())

            if self.author_id_map:
                self.new_author.current(0)
            if self.current_store:
                self.new_store.set(f"{store_id} - {self.current_store['StoreName']}")
            elif self.store_id_map:
                self.new_store.current(0)
        except Exception as err:
            messagebox.showerror("Store Admin Error", str(err))

    # Copy the selected inventory item's price and stock quantity into the update fields for editing
    def _on_admin_inv_select(self, _event):
        selected = self.admin_inv_tree.selection()
        if not selected:
            return
        values = self.admin_inv_tree.item(selected[0], "values")
        self.upd_price.delete(0, tk.END)
        # Remove the dollar sign from the price string before inserting it into the update price entry field
        self.upd_price.insert(0, values[5].replace("$", ""))
        self.upd_qty.delete(0, tk.END)
        self.upd_qty.insert(0, values[6])

    # Validate the input for updating an inventory item and call the database update function then refresh the inventory table
    def handle_update_inventory(self):
        if not self.current_store:
            messagebox.showwarning("Store Partner Required", "Log in as a Store Partner to update inventory.")
            return

        selected = self.admin_inv_tree.selection()
        if not selected:
            messagebox.showwarning("Select Row", "Select an inventory row first.")
            return

        try:
            price = float(self.upd_price.get())
            qty = int(self.upd_qty.get())
            if price < 0 or qty < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Enter non-negative price and stock values.")
            return

        inv_id = int(self.admin_inv_tree.item(selected[0], "values")[0])
        ok, msg = self.db.update_inventory_record(inv_id, price, qty)
        if ok:
            messagebox.showinfo("Inventory Updated", msg)
            self.refresh_store_admin_tab()
        else:
            messagebox.showerror("Update Error", msg)

    # Inserts a new author into the database and returns their AuthorID or finds an existing match
    def _create_or_get_author_id(self, author_name, dob=None, gender=None, genre=None, net_worth=None, nationality=None):
        clean_name = author_name.strip()
        # Check if an existing author matches by name
        for label, a_id in self.author_id_map.items():
            existing_name = label.split(" - ", 1)[1] if " - " in label else label
            if existing_name.lower() == clean_name.lower():
                return a_id

        # Use a DB helper if present on self.db, otherwise insert directly with self.db.get_connection()
        if hasattr(self.db, "create_author"):
            return self.db.create_author(clean_name, dob, gender, genre, net_worth, nationality)

        conn = self.db.get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT AuthorID FROM author WHERE LOWER(AuthorName) = LOWER(%s) LIMIT 1", (clean_name,))
            row = cur.fetchone()
            if row:
                return row[0]

            # Inspect columns in author table so it works regardless of optional columns
            cur.execute("SHOW COLUMNS FROM author")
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

            # Build placeholders for the supplied fields and pass the values as query parameters
            placeholders = ", ".join(["%s"] * len(insert_cols))
            col_list = ", ".join(insert_cols)
            cur.execute(f"INSERT INTO author ({col_list}) VALUES ({placeholders})", tuple(insert_vals))
            new_id = cur.lastrowid
            conn.commit()
            return new_id
        except Exception:
            # Undo any pending author write before reporting the database error
            raise
        finally:
            conn.close()

    # Opens a modal popup to add a new author with full details and selects them in the dropdown
    def handle_open_new_author_dialog(self):
        if not self.current_store:
            messagebox.showwarning("Store Partner Required", "Log in as a Store Partner to add authors or inventory.")
            return

        win = tk.Toplevel(self.root)
        win.title("Add New Author")
        win.configure(bg=BG_CREAM)
        win.transient(self.root)
        win.grab_set()
        win.resizable(False, False)

        header = tk.Frame(win, bg=HEADER_GREEN)
        header.pack(fill="x")
        self._make_label(
            header,
            "Add New Author",
            bg=HEADER_GREEN,
            fg=DARK_GREEN,
            font=("Georgia", 14, "bold"),
            side="left",
            padx=18,
            pady=10,
        )

        body = tk.Frame(win, bg=BG_PANEL, padx=18, pady=14, relief="groove", bd=1)
        body.pack(fill="both", expand=True, padx=16, pady=(14, 10))

        # Reuse author name from the Author dropdown if it was typed in but not yet saved, otherwise leave blank
        prefill_name = self.new_author.get().strip()
        if prefill_name in self.author_id_map:
            prefill_name = ""

        # Create entry fields for author details with default values for DOB, gender, genre, nationality, and net worth
        name_entry = self._make_entry(body, "Author Name *:", default=prefill_name, pad=(2, 6))
        dob_entry = self._make_entry(body, "Date of Birth (YYYY-MM-DD):", default="1948-05-22", pad=(2, 6))
        gender_combo = self._make_combo(body, "Gender:", ["Female", "Male", "Non-Binary", "Other"], "Female", pad=(2, 6))
        genre_entry = self._make_entry(body, "Primary Genre:", default=self.new_genre.get().strip() or "Fiction", pad=(2, 6))
        nat_entry = self._make_entry(body, "Nationality:", default="American", pad=(2, 6))
        nw_entry = self._make_entry(body, "Estimated Net Worth ($):", default="5000000", pad=(2, 6))

        btn_row = tk.Frame(win, bg=BG_CREAM)
        btn_row.pack(fill="x", padx=16, pady=(0, 14))

        # Save author button callback validates the input, creates or retrieves the author ID, updates the author dropdown, and closes the modal
        def save_author():
            a_name = name_entry.get().strip()
            if not a_name:
                messagebox.showwarning("Missing Name", "Please enter the Author's Name.", parent=win)
                return
            # Accept currency symbols and commas in the optional net worth field
            nw_raw = nw_entry.get().strip().replace("$", "").replace(",", "")
            nw_val = None
            if nw_raw:
                try:
                    nw_val = float(nw_raw)
                except ValueError:
                    messagebox.showerror("Invalid Net Worth", "Enter a numeric Net Worth or leave it blank.", parent=win)
                    return

            try:
                new_id = self._create_or_get_author_id(
                    author_name=a_name,
                    dob=dob_entry.get().strip(),
                    gender=gender_combo.get().strip(),
                    genre=genre_entry.get().strip(),
                    net_worth=nw_val,
                    nationality=nat_entry.get().strip(),
                )
                self.refresh_store_admin_tab()
                # Select the saved author so the inventory form can use their ID
                new_label = f"{new_id} - {a_name}"
                self.new_author.set(new_label)
                messagebox.showinfo("Author Saved", f"Author '{a_name}' (ID #{new_id}) is ready!", parent=win)
                win.destroy()
            except Exception as err:
                messagebox.showerror("Database Error", str(err), parent=win)

        self._make_button(btn_row, "Cancel", win.destroy, bg="#6B7280", font=("Arial", 10), side="left", ipadx=12)
        save_btn = self._make_button(btn_row, "Save Author", save_author, bg=DARK_GREEN, side="right", ipadx=14)
        name_entry.focus_set()
        win.bind("<Return>", lambda _e: save_author())
        win.bind("<Escape>", lambda _e: win.destroy())

        win.update_idletasks()
        w = max(440, win.winfo_reqwidth() + 20)
        h = win.winfo_reqheight() + 16
        self.root.update_idletasks()
        # Centers the author dialog over the main window
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - h) // 2
        win.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")

    # Handle creating a new book and adding it to the store inventory and calling the database function to insert the new book and inventory record
    def handle_create_inventory(self):
        if not self.current_store:
            messagebox.showwarning("Store Partner Required", "Log in as a Store Partner to add books to inventory.")
            return

        title = self.new_title.get().strip()
        author_key = self.new_author.get().strip()
        store_key = self.new_store.get()
        genre = self.new_genre.get().strip()
        publisher = self.new_pub.get().strip()
        release_date = self.new_date.get().strip()

        if not title or not author_key or not store_key or not release_date:
            messagebox.showwarning("Missing Fields", "Complete Title, Author, Release Date, and Store.")
            return
        
        try:
            price = float(self.new_price.get())
            qty = int(self.new_qty.get())
            if price < 0 or qty < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Numbers", "Enter valid numeric Price and Quantity values.")
            return

        try:
            if author_key in self.author_id_map:
                author_id = self.author_id_map[author_key]
            else:
                # A typed name can match an existing author or create a new record
                author_id = self._create_or_get_author_id(author_key, genre=genre)

            ok, msg = self.db.create_book_and_inventory(
                title,
                author_id,
                genre,
                publisher,
                release_date,
                self.store_id_map[store_key],
                price,
                qty,
            )
            # If the creation is successful, clear the title entry field, show a confirmation message, and refresh the store inventory tab
            if ok:
                self.new_title.delete(0, tk.END)
                messagebox.showinfo("Created", msg)
                self.refresh_store_admin_tab()
            else:
                messagebox.showerror("Create Error", msg)
        except Exception as err:
            messagebox.showerror("Create Error", str(err))

    # Ask where to save the CSV file and call the database function to export the report data to it
    def handle_export_csv(self, report_type):
        default_name = "customer_orders_report.csv" if report_type == "customers" else "store_inventory_sales_report.csv"
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV Files", "*.csv")],
        )
        # Only export if the user selected a file path
        if filepath:
            ok, msg = self.db.export_report_csv(report_type, filepath)
            if ok:
                messagebox.showinfo("Export Complete", msg)
            else:
                messagebox.showerror("Export Error", msg)

# Create the Tkinter window and run the bookstore application
if __name__ == "__main__":
    app_root = tk.Tk()
    BookstoreApp(app_root)
    app_root.mainloop()
