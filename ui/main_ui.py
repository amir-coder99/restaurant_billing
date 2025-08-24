# restaurant_billing/ui/main_ui.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import csv
import json
from fpdf import FPDF
import os
import sys

# Add the parent directory to the path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.db_utils import init_db, load_menu_items, save_order, get_sales_data, get_most_sold_items
from utils.calculator import calculate_order_totals

class RestaurantBillingSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Restaurant Billing System")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f5f5f5')
        
        # Initialize database
        self.conn, self.cursor = init_db()
        
        # Load menu items
        self.menu_items = load_menu_items(self.cursor)
        
        # Initialize order variables
        self.current_order = []
        self.order_type = "Dine-in"
        self.discount_percent = 0
        
        # Setup UI
        self.setup_ui()
        
        # Load menu to treeview
        self.load_menu_to_treeview()
    
    def setup_ui(self):
        """Setup the main user interface"""
        # Create main frames
        self.root.configure(bg='#f5f5f5')
        
        # Header frame
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame, 
            text="Restaurant Billing System", 
            font=('Arial', 20, 'bold'),
            fg='white',
            bg='#2c3e50'
        )
        title_label.pack(pady=15)
        
        # Main content frame
        main_frame = tk.Frame(self.root, bg='#f5f5f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left frame for menu
        left_frame = tk.Frame(main_frame, bg='#f5f5f5', width=600)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        left_frame.pack_propagate(False)
        
        # Right frame for order details
        right_frame = tk.Frame(main_frame, bg='#f5f5f5', width=400)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        # Menu section
        menu_label = tk.Label(
            left_frame, 
            text="Menu", 
            font=('Arial', 16, 'bold'),
            bg='#f5f5f5'
        )
        menu_label.pack(anchor=tk.W, pady=(0, 10))
        
        # Category filter and search
        filter_frame = tk.Frame(left_frame, bg='#f5f5f5')
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            filter_frame, 
            text="Select Category:", 
            font=('Arial', 10),
            bg='#f5f5f5'
        ).pack(side=tk.LEFT)
        
        categories = ["All"] + list(set([item[2] for item in self.menu_items]))
        self.category_var = tk.StringVar(value="All")
        category_combo = ttk.Combobox(
            filter_frame, 
            textvariable=self.category_var, 
            values=categories,
            state="readonly",
            width=15
        )
        category_combo.pack(side=tk.LEFT, padx=(10, 20))
        category_combo.bind('<<ComboboxSelected>>', self.filter_menu)
        
        tk.Label(
            filter_frame, 
            text="Quick Search:", 
            font=('Arial', 10),
            bg='#f5f5f5'
        ).pack(side=tk.LEFT)
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(
            filter_frame, 
            textvariable=self.search_var,
            width=20
        )
        search_entry.pack(side=tk.LEFT, padx=(10, 0))
        search_entry.bind('<KeyRelease>', self.search_menu)
        
        # Menu treeview
        menu_tree_frame = tk.Frame(left_frame, bg='#f5f5f5')
        menu_tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a frame for the treeview and scrollbar
        tree_container = tk.Frame(menu_tree_frame)
        tree_container.pack(fill=tk.BOTH, expand=True)
        
        # Create the treeview
        columns = ('name', 'category', 'price', 'gst')
        self.menu_tree = ttk.Treeview(
            tree_container, 
            columns=columns, 
            show='headings',
            height=15
        )
        
        # Define headings
        self.menu_tree.heading('name', text='Name')
        self.menu_tree.heading('category', text='Category')
        self.menu_tree.heading('price', text='Price')
        self.menu_tree.heading('gst', text='GST %')
        
        # Define columns
        self.menu_tree.column('name', width=200, anchor=tk.W)
        self.menu_tree.column('category', width=120, anchor=tk.W)
        self.menu_tree.column('price', width=80, anchor=tk.E)
        self.menu_tree.column('gst', width=80, anchor=tk.E)
        
        # Add scrollbar
        menu_scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.menu_tree.yview)
        self.menu_tree.configure(yscrollcommand=menu_scrollbar.set)
        
        # Layout the treeview and scrollbar
        self.menu_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        menu_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind double click to add item
        self.menu_tree.bind('<Double-1>', self.add_item_to_order)
        
        # Add item button
        add_button = tk.Button(
            left_frame, 
            text="Add to Order", 
            command=self.add_selected_item,
            bg='#3498db',
            fg='white',
            font=('Arial', 10, 'bold'),
            height=1,
            width=15
        )
        add_button.pack(pady=(10, 0))
        
        # Order details section
        order_label = tk.Label(
            right_frame, 
            text="Current Order", 
            font=('Arial', 16, 'bold'),
            bg='#f5f5f5'
        )
        order_label.pack(anchor=tk.W, pady=(0, 10))
        
        # Order type selection
        type_frame = tk.Frame(right_frame, bg='#f5f5f5')
        type_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            type_frame, 
            text="Order Type:", 
            font=('Arial', 10),
            bg='#f5f5f5'
        ).pack(side=tk.LEFT)
        
        self.order_type_var = tk.StringVar(value="Dine-in")
        ttk.Radiobutton(
            type_frame, 
            text="Dine-in", 
            variable=self.order_type_var, 
            value="Dine-in",
            command=self.update_order_type
        ).pack(side=tk.LEFT, padx=(10, 5))
        
        ttk.Radiobutton(
            type_frame, 
            text="Takeaway", 
            variable=self.order_type_var, 
            value="Takeaway",
            command=self.update_order_type
        ).pack(side=tk.LEFT, padx=(5, 0))
        
        # Order treeview
        order_tree_frame = tk.Frame(right_frame, bg='#f5f5f5')
        order_tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a frame for the order treeview and scrollbar
        order_tree_container = tk.Frame(order_tree_frame)
        order_tree_container.pack(fill=tk.BOTH, expand=True)
        
        # Create the order treeview
        columns = ('name', 'price', 'gst', 'quantity', 'total')
        self.order_tree = ttk.Treeview(
            order_tree_container, 
            columns=columns, 
            show='headings',
            height=10
        )
        
        # Define headings
        self.order_tree.heading('name', text='Item')
        self.order_tree.heading('price', text='Price')
        self.order_tree.heading('gst', text='GST')
        self.order_tree.heading('quantity', text='Qty')
        self.order_tree.heading('total', text='Total')
        
        # Define columns
        self.order_tree.column('name', width=120, anchor=tk.W)
        self.order_tree.column('price', width=60, anchor=tk.E)
        self.order_tree.column('gst', width=60, anchor=tk.E)
        self.order_tree.column('quantity', width=50, anchor=tk.CENTER)
        self.order_tree.column('total', width=70, anchor=tk.E)
        
        # Add scrollbar
        order_scrollbar = ttk.Scrollbar(order_tree_container, orient=tk.VERTICAL, command=self.order_tree.yview)
        self.order_tree.configure(yscrollcommand=order_scrollbar.set)
        
        # Layout the order treeview and scrollbar
        self.order_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        order_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind right click to remove item
        self.order_tree.bind('<Button-3>', self.show_context_menu)
        
        # Order controls
        controls_frame = tk.Frame(right_frame, bg='#f5f5f5')
        controls_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(
            controls_frame, 
            text="Clear Order", 
            command=self.clear_order,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10, 'bold')
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Discount section
        discount_frame = tk.Frame(right_frame, bg='#f5f5f5')
        discount_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(
            discount_frame, 
            text="Discount %:", 
            font=('Arial', 10),
            bg='#f5f5f5'
        ).pack(side=tk.LEFT)
        
        self.discount_var = tk.StringVar(value="0")
        discount_spinbox = tk.Spinbox(
            discount_frame, 
            from_=0, 
            to=50, 
            textvariable=self.discount_var,
            width=5,
            command=self.update_discount
        )
        discount_spinbox.pack(side=tk.LEFT, padx=(10, 0))
        discount_spinbox.bind('<KeyRelease>', self.update_discount)
        
        # Summary section
        summary_frame = tk.Frame(right_frame, bg='#f5f5f5')
        summary_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Create a grid for the summary
        tk.Label(
            summary_frame, 
            text="Subtotal:", 
            font=('Arial', 10, 'bold'),
            bg='#f5f5f5'
        ).grid(row=0, column=0, sticky=tk.W)
        self.subtotal_var = tk.StringVar(value="$0.00")
        tk.Label(
            summary_frame, 
            textvariable=self.subtotal_var,
            font=('Arial', 10),
            bg='#f5f5f5'
        ).grid(row=0, column=1, sticky=tk.E)
        
        tk.Label(
            summary_frame, 
            text="Discount Amt:", 
            font=('Arial', 10, 'bold'),
            bg='#f5f5f5'
        ).grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.discount_amt_var = tk.StringVar(value="-$0.00")
        tk.Label(
            summary_frame, 
            textvariable=self.discount_amt_var,
            font=('Arial', 10),
            bg='#f5f5f5'
        ).grid(row=1, column=1, sticky=tk.E, pady=(5, 0))
        
        tk.Label(
            summary_frame, 
            text="GST:", 
            font=('Arial', 10, 'bold'),
            bg='#f5f5f5'
        ).grid(row=2, column=0, sticky=tk.W, pady=(5, 0))
        self.gst_var = tk.StringVar(value="$0.00")
        tk.Label(
            summary_frame, 
            textvariable=self.gst_var,
            font=('Arial', 10),
            bg='#f5f5f5'
        ).grid(row=2, column=1, sticky=tk.E, pady=(5, 0))
        
        tk.Label(
            summary_frame, 
            text="Total:", 
            font=('Arial', 12, 'bold'),
            bg='#f5f5f5'
        ).grid(row=3, column=0, sticky=tk.W, pady=(10, 0))
        self.total_var = tk.StringVar(value="$0.00")
        tk.Label(
            summary_frame, 
            textvariable=self.total_var,
            font=('Arial', 12, 'bold'),
            bg='#f5f5f5'
        ).grid(row=3, column=1, sticky=tk.E, pady=(10, 0))
        
        summary_frame.columnconfigure(0, weight=1)
        summary_frame.columnconfigure(1, weight=1)
        
        # Payment buttons
        button_frame = tk.Frame(right_frame, bg='#f5f5f5')
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        tk.Button(
            button_frame, 
            text="Cash Payment", 
            command=lambda: self.process_payment("Cash"),
            bg='#2ecc71',
            fg='white',
            font=('Arial', 10, 'bold'),
            height=2
        ).pack(fill=tk.X, pady=(0, 5))
        
        tk.Button(
            button_frame, 
            text="Card Payment", 
            command=lambda: self.process_payment("Card"),
            bg='#3498db',
            fg='white',
            font=('Arial', 10, 'bold'),
            height=2
        ).pack(fill=tk.X, pady=(0, 5))
        
        tk.Button(
            button_frame, 
            text="UPI Payment", 
            command=lambda: self.process_payment("UPI"),
            bg='#9b59b6',
            fg='white',
            font=('Arial', 10, 'bold'),
            height=2
        ).pack(fill=tk.X)
        
        # Reports section
        reports_frame = tk.Frame(right_frame, bg="#d83939")
        reports_frame.pack(fill=tk.X, pady=(20, 0))
        
        tk.Button(
            reports_frame, 
            text="Generate Reports", 
            command=self.generate_reports,
            bg='#f39c12',
            fg='white',
            font=('Arial', 10, 'bold')
        ).pack(fill=tk.X)
    
    def load_menu_to_treeview(self):
        """Load menu items to treeview based on category and search filters"""
        # Clear existing items
        for item in self.menu_tree.get_children():
            self.menu_tree.delete(item)
        
        # Get selected category and search text
        category = self.category_var.get()
        search_text = self.search_var.get().lower()
        
        # Add items to treeview
        for item in self.menu_items:
            item_id, name, item_category, price, gst = item
            
            # Apply category filter
            if category != "All" and item_category != category:
                continue
                
            # Apply search filter
            if search_text and search_text not in name.lower():
                continue
                
            self.menu_tree.insert('', tk.END, values=(
                name, item_category, f"${price:.2f}", f"{gst}%"
            ), tags=(str(item_id),))
    
    def filter_menu(self, event=None):
        """Filter menu by category"""
        self.load_menu_to_treeview()
    
    def search_menu(self, event=None):
        """Search menu items based on text input"""
        self.load_menu_to_treeview()
    
    def add_selected_item(self):
        """Add selected item from menu to order"""
        selection = self.menu_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item from the menu.")
            return
        
        item_id = int(self.menu_tree.item(selection[0], "tags")[0])
        self.add_item_to_order_by_id(item_id)
    
    def add_item_to_order(self, event):
        """Add item to order on double click"""
        selection = self.menu_tree.selection()
        if selection:
            item_id = int(self.menu_tree.item(selection[0], "tags")[0])
            self.add_item_to_order_by_id(item_id)
    
    def add_item_to_order_by_id(self, item_id):
        """Add item to order by ID"""
        # Find the item in menu
        for item in self.menu_items:
            if item[0] == item_id:
                _, name, _, price, gst = item
                
                # Check if item already in order
                for order_item in self.current_order:
                    if order_item['id'] == item_id:
                        # Increase quantity
                        order_item['quantity'] += 1
                        self.update_order_display()
                        return
                
                # Add new item to order
                self.current_order.append({
                    'id': item_id,
                    'name': name,
                    'price': price,
                    'gst': gst,
                    'quantity': 1
                })
                
                self.update_order_display()
                return
    
    def show_context_menu(self, event):
        """Show context menu to remove item from order"""
        selection = self.order_tree.identify_row(event.y)
        if selection:
            self.order_tree.selection_set(selection)
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="Remove Item", command=self.remove_selected_item)
            menu.post(event.x_root, event.y_root)
    
    def remove_selected_item(self):
        """Remove selected item from order"""
        selection = self.order_tree.selection()
        if not selection:
            return
        
        item_index = self.order_tree.index(selection[0])
        if 0 <= item_index < len(self.current_order):
            self.current_order.pop(item_index)
            self.update_order_display()
    
    def update_order_display(self):
        """Update the order display and calculations"""
        # Clear order tree
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        
        # Add items to order tree
        subtotal = 0
        gst_amount = 0
        
        for item in self.current_order:
            item_total = item['price'] * item['quantity']
            item_gst = item_total * (item['gst'] / 100)
            
            self.order_tree.insert('', tk.END, values=(
                item['name'],
                f"${item['price']:.2f}",
                f"${item_gst:.2f}",
                item['quantity'],
                f"${item_total:.2f}"
            ))
            
            subtotal += item_total
            gst_amount += item_gst
        
        # Calculate discount
        discount_percent = float(self.discount_var.get())
        discount_amount = subtotal * (discount_percent / 100)
        
        # Calculate total
        total = subtotal - discount_amount + gst_amount
        
        # Update display
        self.subtotal_var.set(f"${subtotal:.2f}")
        self.discount_amt_var.set(f"-${discount_amount:.2f}")
        self.gst_var.set(f"${gst_amount:.2f}")
        self.total_var.set(f"${total:.2f}")
    
    def update_order_type(self):
        """Update order type"""
        self.order_type = self.order_type_var.get()
    
    def update_discount(self, event=None):
        """Update discount calculation"""
        try:
            discount = float(self.discount_var.get())
            if discount < 0 or discount > 50:
                raise ValueError("Discount must be between 0 and 50")
            self.update_order_display()
        except ValueError:
            self.discount_var.set("0")
            messagebox.showerror("Invalid Discount", "Discount must be a number between 0 and 50")
    
    def clear_order(self):
        """Clear the current order"""
        if not self.current_order:
            return
        
        if messagebox.askyesno("Clear Order", "Are you sure you want to clear the current order?"):
            self.current_order = []
            self.discount_var.set("0")
            self.update_order_display()
    
    def process_payment(self, method):
        """Process payment and generate bill"""
        if not self.current_order:
            messagebox.showwarning("Empty Order", "Cannot process payment for an empty order.")
            return
        
        # Calculate totals
        totals = calculate_order_totals(self.current_order, float(self.discount_var.get()))
        
        # Save order to database
        try:
            datetime_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            order_data = (
                self.order_type, 
                totals['subtotal'], 
                totals['discount_amount'], 
                totals['gst_amount'], 
                totals['total'], 
                method, 
                datetime_str
            )
            
            order_id = save_order(self.conn, self.cursor, order_data, self.current_order)
            
            # Generate bill
            self.generate_bill(order_id, method, datetime_str, totals)
            
            # Clear order
            self.current_order = []
            self.discount_var.set("0")
            self.update_order_display()
            
            messagebox.showinfo("Payment Successful", f"Payment processed successfully using {method}.\nBill has been generated.")
            
        except Exception as e:
            messagebox.showerror("Database Error", f"Error saving order: {str(e)}")
    
    def generate_bill(self, order_id, payment_method, datetime_str, totals):
        """Generate bill for the order"""
        # Create bills directory if it doesn't exist
        bills_dir = os.path.join('data', 'bills')
        if not os.path.exists(bills_dir):
            os.makedirs(bills_dir)
        
        # Generate PDF bill
        pdf = FPDF()
        pdf.add_page()
        
        # Set font
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "RESTAURANT BILL", 0, 1, 'C')
        pdf.ln(5)
        
        # Order details
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, f"Order ID: {order_id}", 0, 1)
        pdf.cell(0, 10, f"Order Type: {self.order_type}", 0, 1)
        pdf.cell(0, 10, f"Date & Time: {datetime_str}", 0, 1)
        pdf.cell(0, 10, f"Payment Method: {payment_method}", 0, 1)
        pdf.ln(5)
        
        # Table header
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(80, 10, "Item", 1, 0, 'C')
        pdf.cell(30, 10, "Qty", 1, 0, 'C')
        pdf.cell(30, 10, "Price", 1, 0, 'C')
        pdf.cell(30, 10, "Total", 1, 1, 'C')
        
        # Table rows
        pdf.set_font("Arial", '', 12)
        for item in self.current_order:
            item_total = item['price'] * item['quantity']
            pdf.cell(80, 10, item['name'], 1, 0)
            pdf.cell(30, 10, str(item['quantity']), 1, 0, 'C')
            pdf.cell(30, 10, f"${item['price']:.2f}", 1, 0, 'R')
            pdf.cell(30, 10, f"${item_total:.2f}", 1, 1, 'R')
        
        # Summary
        pdf.ln(5)
        pdf.cell(0, 10, f"Subtotal: ${totals['subtotal']:.2f}", 0, 1, 'R')
        pdf.cell(0, 10, f"Discount: -${totals['discount_amount']:.2f}", 0, 1, 'R')
        pdf.cell(0, 10, f"GST: ${totals['gst_amount']:.2f}", 0, 1, 'R')
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, f"Total: ${totals['total']:.2f}", 0, 1, 'R')
        
        # Save PDF
        pdf_filename = f"bill_{order_id}{datetime_str.replace(':', '-').replace(' ', '')}.pdf"
        pdf_path = os.path.join(bills_dir, pdf_filename)
        pdf.output(pdf_path)
        
        # Also generate JSON and CSV versions
        bill_data = {
            "order_id": order_id,
            "order_type": self.order_type,
            "datetime": datetime_str,
            "payment_method": payment_method,
            "items": [
                {
                    "name": item['name'],
                    "quantity": item['quantity'],
                    "price": item['price'],
                    "gst_percent": item['gst'],
                    "total": item['price'] * item['quantity']
                } for item in self.current_order
            ],
            "subtotal": totals['subtotal'],
            "discount_amount": totals['discount_amount'],
            "gst_amount": totals['gst_amount'],
            "total": totals['total']
        }
        
        # Save JSON
        json_filename = f"bill_{order_id}{datetime_str.replace(':', '-').replace(' ', '')}.json"
        json_path = os.path.join(bills_dir, json_filename)
        with open(json_path, 'w') as f:
            json.dump(bill_data, f, indent=4)
        
        # Save CSV
        csv_filename = f"bill_{order_id}{datetime_str.replace(':', '-').replace(' ', '')}.csv"
        csv_path = os.path.join(bills_dir, csv_filename)
        with open(csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Order ID", order_id])
            writer.writerow(["Order Type", self.order_type])
            writer.writerow(["Date & Time", datetime_str])
            writer.writerow(["Payment Method", payment_method])
            writer.writerow([])
            writer.writerow(["Item", "Quantity", "Price", "GST %", "Total"])
            
            for item in self.current_order:
                writer.writerow([
                    item['name'],
                    item['quantity'],
                    item['price'],
                    item['gst'],
                    item['price'] * item['quantity']
                ])
            
            writer.writerow([])
            writer.writerow(["Subtotal", "", "", "", totals['subtotal']])
            writer.writerow(["Discount", "", "", "", f"-{totals['discount_amount']}"])
            writer.writerow(["GST", "", "", "", totals['gst_amount']])
            writer.writerow(["Total", "", "", "", totals['total']])
    
    def generate_reports(self):
        """Generate sales reports with daily, weekly, and monthly summaries"""
        try:
            # Create reports directory if it doesn't exist
            reports_dir = os.path.join('data', 'reports')
            if not os.path.exists(reports_dir):
                os.makedirs(reports_dir)
            
            # Get date range for report
            today = datetime.datetime.now().strftime("%Y-%m-%d")
            week_ago = (datetime.datetime.now() - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
            month_ago = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime("%Y-%m-%d")
            
            # Generate daily report
            daily_orders = get_sales_data(self.cursor, f"{today} 00:00:00", f"{today} 23:59:59")
            daily_items = get_most_sold_items(self.cursor, f"{today} 00:00:00", f"{today} 23:59:59")
            daily_total = sum(order[5] for order in daily_orders) if daily_orders else 0
            
            # Generate weekly report
            weekly_orders = get_sales_data(self.cursor, f"{week_ago} 00:00:00", f"{today} 23:59:59")
            weekly_items = get_most_sold_items(self.cursor, f"{week_ago} 00:00:00", f"{today} 23:59:59")
            weekly_total = sum(order[5] for order in weekly_orders) if weekly_orders else 0
            
            # Generate monthly report
            monthly_orders = get_sales_data(self.cursor, f"{month_ago} 00:00:00", f"{today} 23:59:59")
            monthly_items = get_most_sold_items(self.cursor, f"{month_ago} 00:00:00", f"{today} 23:59:59")
            monthly_total = sum(order[5] for order in monthly_orders) if monthly_orders else 0
            
            # Get all-time most sold items
            all_time_items = get_most_sold_items(self.cursor)
            
            # Create report data
            report_data = {
                "daily": {
                    "date": today,
                    "total_orders": len(daily_orders),
                    "total_revenue": daily_total,
                    "orders": daily_orders,
                    "most_sold_items": daily_items
                },
                "weekly": {
                    "start_date": week_ago,
                    "end_date": today,
                    "total_orders": len(weekly_orders),
                    "total_revenue": weekly_total,
                    "orders": weekly_orders,
                    "most_sold_items": weekly_items
                },
                "monthly": {
                    "start_date": month_ago,
                    "end_date": today,
                    "total_orders": len(monthly_orders),
                    "total_revenue": monthly_total,
                    "orders": monthly_orders,
                    "most_sold_items": monthly_items
                },
                "all_time": {
                    "most_sold_items": all_time_items
                }
            }
            
            # Save JSON report
            json_filename = f"sales_report_{today}.json"
            json_path = os.path.join(reports_dir, json_filename)
            with open(json_path, 'w') as f:
                json.dump(report_data, f, indent=4)
            
            # Save CSV report
            csv_filename = f"sales_report_{today}.csv"
            csv_path = os.path.join(reports_dir, csv_filename)
            with open(csv_path, 'w', newline='') as f:
                writer = csv.writer(f)
                
                # Daily summary
                writer.writerow(["Daily Report", today])
                writer.writerow(["Total Orders", report_data['daily']['total_orders']])
                writer.writerow(["Total Revenue", report_data['daily']['total_revenue']])
                writer.writerow([])
                
                # Weekly summary
                writer.writerow(["Weekly Report", f"{week_ago} to {today}"])
                writer.writerow(["Total Orders", report_data['weekly']['total_orders']])
                writer.writerow(["Total Revenue", report_data['weekly']['total_revenue']])
                writer.writerow([])
                
                # Monthly summary
                writer.writerow(["Monthly Report", f"{month_ago} to {today}"])
                writer.writerow(["Total Orders", report_data['monthly']['total_orders']])
                writer.writerow(["Total Revenue", report_data['monthly']['total_revenue']])
                writer.writerow([])
                
                # Most sold items (All Time)
                writer.writerow(["All Time Most Sold Items"])
                writer.writerow(["Item", "Category", "Quantity Sold", "Total Revenue"])
                for item in report_data['all_time']['most_sold_items']:
                    writer.writerow(item)
                
                writer.writerow([])
                
                # Daily most sold items
                writer.writerow(["Today's Most Sold Items"])
                writer.writerow(["Item", "Category", "Quantity Sold", "Total Revenue"])
                for item in report_data['daily']['most_sold_items']:
                    writer.writerow(item)
            
            # Generate PDF report
            pdf = FPDF()
            pdf.add_page()
            
            # Set font
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(0, 10, "SALES REPORT", 0, 1, 'C')
            pdf.ln(5)
            
            # Daily summary
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, f"Daily Report - {today}", 0, 1)
            pdf.set_font("Arial", '', 12)
            pdf.cell(0, 10, f"Total Orders: {report_data['daily']['total_orders']}", 0, 1)
            pdf.cell(0, 10, f"Total Revenue: ${report_data['daily']['total_revenue']:.2f}", 0, 1)
            pdf.ln(5)
            
            # Weekly summary
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, f"Weekly Report - {week_ago} to {today}", 0, 1)
            pdf.set_font("Arial", '', 12)
            pdf.cell(0, 10, f"Total Orders: {report_data['weekly']['total_orders']}", 0, 1)
            pdf.cell(0, 10, f"Total Revenue: ${report_data['weekly']['total_revenue']:.2f}", 0, 1)
            pdf.ln(5)
            
            # Monthly summary
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, f"Monthly Report - {month_ago} to {today}", 0, 1)
            pdf.set_font("Arial", '', 12)
            pdf.cell(0, 10, f"Total Orders: {report_data['monthly']['total_orders']}", 0, 1)
            pdf.cell(0, 10, f"Total Revenue: ${report_data['monthly']['total_revenue']:.2f}", 0, 1)
            pdf.ln(10)
            
            # Most sold items
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, "All Time Most Sold Items", 0, 1)
            pdf.set_font("Arial", '', 12)
            
            for i, item in enumerate(report_data['all_time']['most_sold_items'], 1):
                if i > 10:  # Show only top 10 items
                    break
                pdf.cell(0, 10, f"{i}. {item[0]} - Sold: {item[2]}, Revenue: ${item[3]:.2f}", 0, 1)
            
            # Save PDF
            pdf_filename = f"sales_report_{today}.pdf"
            pdf_path = os.path.join(reports_dir, pdf_filename)
            pdf.output(pdf_path)
            
            messagebox.showinfo("Report Generated", f"Sales reports have been generated in the reports directory.\n\nFiles created:\n- {json_filename}\n- {csv_filename}\n- {pdf_filename}")
            
        except Exception as e:
            messagebox.showerror("Report Error", f"Error generating reports: {str(e)}")