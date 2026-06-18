import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import customtkinter as ctk
from PIL import Image, ImageTk, ImageOps
import os
from departments_courses import get_departments, get_courses_by_department

class AdminDashboard(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.is_initialized = False
        
        self.loading_overlay = ctk.CTkFrame(self, fg_color="#f8fafc")
        
        loading_card = ctk.CTkFrame(self.loading_overlay, fg_color="white", corner_radius=15, 
                                    border_width=1, border_color="#e5e7eb")
        loading_card.place(relx=0.5, rely=0.5, anchor="center")
        
        self.loading_icon = ctk.CTkLabel(loading_card, text="⏳", font=("Segoe UI", 48))

        self.loading_icon.pack(pady=(25, 10))
        
        self.loading_label = ctk.CTkLabel(loading_card, text="Preparing admin dashboard...", 
                                     font=("Segoe UI", 16, "bold"), text_color="#1e40af")
        self.loading_label.pack(padx=50, pady=(0, 15))
        
        self.loading_progress = ctk.CTkProgressBar(loading_card, width=250, height=8, 
                                                   progress_color="#3b82f6", fg_color="#e5e7eb")
        self.loading_progress.pack(pady=(0, 30), padx=40)
        self.loading_progress.set(0)

        self.setup_treeview_style()
        self.header_frame = ctk.CTkFrame(self, fg_color="#1e40af", corner_radius=0)
        self.header_frame.pack(fill="x", side="top")
        
        header_content = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=25, pady=15)
        
        try:
            logo_img_data = Image.open("assets/SSSIS_Logo.png")
            self.header_logo = ctk.CTkImage(light_image=logo_img_data, dark_image=logo_img_data, size=(45, 45))
        except Exception as e:
            print(f"Error loading header logo: {e}")
            self.header_logo = None


        self.title_label = ctk.CTkLabel(header_content, text="Admin Dashboard", 
                                        image=self.header_logo, compound="left", padx=10,
                                        font=("Segoe UI", 28, "bold"), text_color="white")
        self.title_label.pack(side="left", anchor="w")
        
        self.btn_logout = ctk.CTkButton(header_content, text="🚪 Logout", width=120, height=40,
                                        fg_color="#ef4444", hover_color="#dc2626",
                                        font=("Segoe UI", 11, "bold"),
                                        command=self.controller.logout_user)
        self.btn_logout.pack(side="right", padx=10)
        
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=0, pady=0)

        self.tabview._segmented_button.configure(font=("Segoe UI", 18, "bold"))
        
        self.tab_supplies = self.tabview.add("📦 Inventory Management")
        self.tab_requests = self.tabview.add("📋 Supply Requests")
        self.tab_distribution = self.tabview.add("📊 Distribution Tracking")
        self.tab_accounts = self.tabview.add("👥 User Accounts")
        
        self.build_supplies_tab()
        self.build_requests_tab()
        self.build_distribution_tab()
        self.build_accounts_tab()

    def initialize_if_needed(self):
        """Called when frame is shown to initialize admin data."""
        if not self.is_initialized:
            self.loading_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.loading_overlay.tkraise()
            
            self.after(500, self._perform_initialization)

    def _perform_initialization(self):
        """Internal method to run the actual data loading with smooth UI updates."""
        try:
            if not self.controller.current_user:
                return

            self.loading_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.loading_overlay.tkraise()
            self.loading_progress.set(0.1)
            
            self.loading_label.configure(text="Loading inventory supplies...")
            self.loading_progress.set(0.3)
            self.update_idletasks()
            self.load_supplies()
            
            self.loading_label.configure(text="Loading supply requests...")
            self.loading_progress.set(0.5)
            self.update_idletasks()
            self.load_requests()
            
            self.loading_label.configure(text="Loading distribution records...")
            self.loading_progress.set(0.7)
            self.update_idletasks()
            self.load_distributions()
            
            self.loading_label.configure(text="Loading user accounts...")
            self.loading_progress.set(0.9)
            self.update_idletasks()
            self.load_accounts()
            if hasattr(self, 'load_student_info'):
                self.load_student_info()
            
            self.loading_label.configure(text="Finalizing dashboard...")
            self.loading_progress.set(1.0)
            self.update_idletasks()
            
            self.is_initialized = True
            
            self.after(300, self.loading_overlay.place_forget)
            
        except Exception as e:
            print(f"Initialization Error: {e}")
            messagebox.showerror("Initialization Error", f"Failed to load dashboard data: {e}")
            self.loading_overlay.place_forget()    

    def auto_refresh(self):
        if hasattr(self, 'load_requests'): self.load_requests()
        if hasattr(self, 'load_distributions'): self.load_distributions()
        if hasattr(self, 'load_supplies'): self.load_supplies()
        
        self.after(30000, self.auto_refresh)

    def setup_treeview_style(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", 
                        background="#ffffff",
                        foreground="#1f2937",
                        rowheight=42,
                        fieldbackground="#ffffff",
                        bordercolor="#e5e7eb",
                        borderwidth=1,
                        font=("Segoe UI", 11),
                        padding=10) 
        style.map("Treeview", 
                  background=[('selected', '#3b82f6')],
                  foreground=[('selected', 'white')])
        style.configure("Treeview.Heading", 
                        background="#f3f4f6", 
                        foreground="#1f2937", 
                        relief="flat",
                        font=("Segoe UI", 12, "bold"),
                        padding=12,
                        borderwidth=1,
                        bordercolor="#d1d5db") 
        style.map("Treeview.Heading", background=[('active', '#e5e7eb')], relief=[('pressed', 'sunken')])

    def build_supplies_tab(self):
        """Builds the table to view and manage INVENTORY_ITEM"""
        search_frame = ctk.CTkFrame(self.tab_supplies, fg_color="#f8f9fa", corner_radius=10)
        search_frame.pack(fill="x", padx=20, pady=15)
        
        search_inner = ctk.CTkFrame(search_frame, fg_color="transparent")
        search_inner.pack(fill="both", padx=15, pady=12)
        
        ctk.CTkLabel(search_inner, text="🔍 Search:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 8))
        
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.filter_supplies())
        search_entry = ctk.CTkEntry(search_inner, textvariable=self.search_var, width=220, height=35, 
                                   placeholder_text="Search by name...")
        search_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(search_inner, text="📂 Category:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(15, 8))
        self.category_filter_var = tk.StringVar(value="All")
        category_filter = ctk.CTkComboBox(search_inner, variable=self.category_filter_var, 
                                       values=["All", "Apparel & Uniforms", "Student IDs & Accessories", 
                                              "Testing & Stationery", "School Merchandise"], 
                                       state="readonly", width=200, height=35, command=lambda e: self.filter_supplies())
        category_filter.pack(side="left", padx=5)

        self.inventory_scroll = ctk.CTkScrollableFrame(self.tab_supplies, fg_color="transparent")
        self.inventory_scroll.pack(fill="both", expand=True, pady=10, padx=20)
        
        self.inventory_scroll.grid_columnconfigure((0, 1, 2, 3), weight=1)

        btn_frame = ctk.CTkFrame(self.tab_supplies, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 20), padx=20)
        
        ctk.CTkButton(btn_frame, text="➕ Add Product", fg_color="#22c55e", hover_color="#16a34a", width=130, height=40,
                  font=("Segoe UI", 12, "bold"), command=self.open_add_product_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔄 Refresh", width=130, height=40, font=("Segoe UI", 12, "bold"),
                  command=self.load_supplies).pack(side="right", padx=5)
        
        self.load_supplies()

    def filter_supplies(self):
        """Filters the supplies based on search and category filter and displays them as cards."""
        search_term = self.search_var.get().lower()
        category_filter = self.category_filter_var.get()
        
        for widget in self.inventory_scroll.winfo_children():
            widget.destroy()
            
        supplies = self.controller.db.fetch_supplies()
        
        row, col = 0, 0
        for supply in supplies:
            name = supply['name'].lower()
            category = supply['category']
            quantity = supply['quantity']
            item_id = supply['item_id']
            
            if (search_term in name or search_term in category.lower()) and \
               (category_filter == "All" or category == category_filter):
                
                total_stock = quantity
                size_display = ""
                if category == "Apparel & Uniforms":
                    size_stock = self.controller.db.fetch_size_stock(item_id)
                    if size_stock:
                        total_stock = sum(filter(None, [size_stock.get(s, 0) for s in ['xs', 's', 'm', 'l', 'xl', 'xxl']]))
                        size_display = " | " + " ".join([f"{s.upper()}:{size_stock.get(s, 0)}" for s in ['xs', 's', 'm', 'l', 'xl', 'xxl']])

                photo_data = self.controller.db.fetch_product_photo(item_id)
                
                if total_stock == 0:
                    border_color = "#ef4444" 
                    border_width = 3
                    bg_color = "#fef2f2"
                    stock_color = "#dc2626"
                    stock_status = "🔴 OUT OF STOCK"
                elif total_stock <= 10:
                    border_color = "#f59e0b"
                    border_width = 3
                    bg_color = "#fffbf0"
                    stock_color = "#d97706"
                    stock_status = "🟠 LOW STOCK"
                else:
                    border_color = "#10b981" 
                    border_width = 2
                    bg_color = "#f0fdf4"
                    stock_color = "#059669"
                    stock_status = "✓ In Stock"

                card = ctk.CTkFrame(self.inventory_scroll, fg_color=bg_color, corner_radius=12, 
                                    border_width=border_width, border_color=border_color)
                card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")
                
            
                badge_frame = ctk.CTkFrame(card, fg_color=border_color, corner_radius=6)
                badge_frame.pack(anchor="ne", padx=8, pady=8)
                ctk.CTkLabel(badge_frame, text=stock_status, font=("Segoe UI", 9, "bold"), 
                            text_color="white").pack(padx=8, pady=4)
        
                img_frame = ctk.CTkFrame(card, fg_color="transparent", height=160, corner_radius=10)
                img_frame.pack(fill="x", padx=10, pady=10)
                img_frame.pack_propagate(False)
                
                img_label = ctk.CTkLabel(img_frame, text="📦", font=("Segoe UI", 50), text_color="lightgray")
                img_label.pack(expand=True, fill="both")
                
                if photo_data and photo_data.get('url'):
                    try:
                        img_path = photo_data['url']
                        if os.path.exists(img_path):
                            pil_img = Image.open(img_path)
                            # Keep the perfect 1:1 square shape
                            pil_img.thumbnail((160, 160), Image.Resampling.LANCZOS)
                            ctk_img = ctk.CTkImage(light_image=pil_img, size=pil_img.size)
                            img_label.configure(image=ctk_img, text="")
                            img_label.image = ctk_img
                    except:
                        pass
                
                info_frame = ctk.CTkFrame(card, fg_color="transparent")
                info_frame.pack(fill="x", padx=12, pady=(0, 8))
                
                ctk.CTkLabel(info_frame, text=supply['name'], font=("Segoe UI", 13, "bold"), 
                            wraplength=160, justify="center").pack(pady=(5, 2))
                
                ctk.CTkLabel(info_frame, text=category, font=("Segoe UI", 10), 
                            text_color="#6b7280").pack()
                
                stock_frame = ctk.CTkFrame(card, fg_color=border_color, corner_radius=8)
                stock_frame.pack(fill="x", padx=12, pady=8)
                
                ctk.CTkLabel(stock_frame, text=f"📊 Stock: {total_stock}", 
                            font=("Segoe UI", 12, "bold"), text_color="white").pack(pady=6)
                
                if category == "Apparel & Uniforms" and size_stock:
                    sizes_frame = ctk.CTkFrame(card, fg_color="transparent")
                    sizes_frame.pack(fill="x", padx=12, pady=(0, 8))
                    
                    sizes = ['xs', 's', 'm', 'l', 'xl', 'xxl']
                    for i, s in enumerate(sizes):
                        qty = size_stock.get(s, 0) or 0
                        r, c = i // 3, i % 3  
                        
                        if qty == 0:
                            bg_color, text_color = "#fee2e2", "#ef4444" 
                        elif qty <= 10:
                            bg_color, text_color = "#ffedd5", "#ea580c" 
                        else:
                            bg_color, text_color = "#f3f4f6", "#4b5563" 
                            
                        badge = ctk.CTkFrame(sizes_frame, fg_color=bg_color, corner_radius=6)
                        badge.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
                        sizes_frame.grid_columnconfigure(c, weight=1)
                        
                        ctk.CTkLabel(badge, text=f"{s.upper()}: {qty}", font=("Segoe UI", 9, "bold"), text_color=text_color).pack(padx=2, pady=2)

                btn_frame = ctk.CTkFrame(card, fg_color="transparent")
                btn_frame.pack(pady=10, fill="x", padx=10)
                
                ctk.CTkButton(btn_frame, text="✏️ Edit", width=70, height=32, fg_color="#f59e0b",
                            hover_color="#d97706", font=("Segoe UI", 11, "bold"),
                              command=lambda id=item_id: self.open_edit_product_window_by_id(id)).pack(side="left", expand=True, padx=2)
                ctk.CTkButton(btn_frame, text="🗑️ Delete", width=70, height=32, fg_color="#ef4444",
                            hover_color="#dc2626", font=("Segoe UI", 11, "bold"),
                              command=lambda id=item_id: self.delete_product_by_id(id)).pack(side="left", expand=True, padx=2)

                col += 1
                if col > 3:
                    col = 0
                    row += 1

    def open_edit_product_window_by_id(self, item_id):
        self.open_edit_product_window(item_id)

    def delete_product_by_id(self, item_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this product?"):
            if self.controller.db.delete_product(item_id):
                messagebox.showinfo("Success", "Product deleted successfully.")
                self.load_supplies()
            else:
                messagebox.showerror("Error", "Failed to delete product.")

    
    def load_supplies(self):
        """Clears the table and loads fresh data from database."""
        self.filter_supplies()

    def open_add_product_window(self):
        """Creates a pop-up modal to add a new product with photo upload."""
        modal = ctk.CTkToplevel(self)
        modal.title("Add New Product")
        modal.geometry("700x950")
        modal.grab_set()
        modal.attributes('-topmost', True)
        
        scroll_frame = ctk.CTkScrollableFrame(modal, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(scroll_frame, text="PRODUCT INFORMATION", font=("Segoe UI", 20, "bold"), text_color="#1f538d").pack(pady=(10, 20))
        
        form_container = ctk.CTkFrame(scroll_frame, fg_color="white", corner_radius=15, border_width=1, border_color="#e5e7eb")
        form_container.pack(fill="both", expand=True, padx=10, pady=10)

        def create_entry(parent, label_text):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.pack(fill="x", padx=25, pady=12)
            ctk.CTkLabel(frame, text=label_text, font=("Segoe UI", 13, "bold"), width=130, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(frame, height=35, font=("Segoe UI", 13))
            entry.pack(side="left", fill="x", expand=True)
            return entry

        ent_name = create_entry(form_container, "Product Name:")
        
        desc_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        desc_frame.pack(fill="x", padx=25, pady=12)
        ctk.CTkLabel(desc_frame, text="Description:", font=("Segoe UI", 13, "bold"), width=130, anchor="nw").pack(side="left", pady=5)
        ent_desc = ctk.CTkTextbox(desc_frame, height=100, font=("Segoe UI", 13), border_width=2)
        ent_desc.pack(side="left", fill="x", expand=True)
        
        frame_cat = ctk.CTkFrame(form_container, fg_color="transparent")
        frame_cat.pack(fill="x", padx=25, pady=12)
        ctk.CTkLabel(frame_cat, text="Category:", font=("Segoe UI", 13, "bold"), width=130, anchor="w").pack(side="left")
        combo_cat = ctk.CTkComboBox(frame_cat, values=["Apparel & Uniforms", "Student IDs & Accessories", 
                                                      "Testing & Stationery", "School Merchandise"], 
                                 state="readonly", height=35, font=("Segoe UI", 13))
        combo_cat.pack(side="left", fill="x", expand=True)
        
        stock_frame = ctk.CTkFrame(form_container, fg_color="#f8fafc", corner_radius=10)
        stock_frame.pack(fill="both", expand=False, padx=25, pady=15)
        
        stock_data = {
            'size_entries': {},
            'ent_size': None,
            'ent_quantity': None
        }
        
        def toggle_stock_fields(*args):
            """Toggle between quantity and size fields based on category selection."""
            for widget in stock_frame.winfo_children():
                widget.destroy()
            stock_data['size_entries'].clear()
            stock_data['ent_size'] = None
            stock_data['ent_quantity'] = None
            
            if combo_cat.get() == "Apparel & Uniforms":
                ctk.CTkLabel(stock_frame, text="Size Inventory", font=("Segoe UI", 14, "bold"), text_color="#1f538d").pack(pady=(10, 10))
                
                grid_frame = ctk.CTkFrame(stock_frame, fg_color="transparent")
                grid_frame.pack(fill="x", pady=5, padx=10)
                
                for i, size in enumerate(["XS", "S", "M", "L", "XL", "XXL"]):
                    r, c = i // 2, i % 2
                    frame = ctk.CTkFrame(grid_frame, fg_color="transparent")
                    frame.grid(row=r, column=c, padx=15, pady=8, sticky="ew")
                    ctk.CTkLabel(frame, text=f"{size}:", font=("Segoe UI", 13), width=50, anchor="w").pack(side="left")
                    entry = ctk.CTkEntry(frame, width=100, height=30)
                    entry.insert(0, "0")
                    entry.pack(side="left", padx=5)
                    stock_data['size_entries'][size.lower()] = entry
            else:
                frame_qty = ctk.CTkFrame(stock_frame, fg_color="transparent")
                frame_qty.pack(fill="x", pady=20, padx=20)
                ctk.CTkLabel(frame_qty, text="Total Stock Quantity:", font=("Segoe UI", 13, "bold"), width=150, anchor="w").pack(side="left")
                entry_qty = ctk.CTkEntry(frame_qty, height=35)
                entry_qty.pack(side="left", fill="x", expand=True)
                stock_data['ent_quantity'] = entry_qty

        combo_cat.configure(command=toggle_stock_fields)
        toggle_stock_fields()
        
        # Photo section
        ctk.CTkLabel(form_container, text="Product Photo", font=("Segoe UI", 14, "bold"), text_color="#1f538d").pack(pady=(15, 5))
        
        photo_path_var = tk.StringVar(value="No photo selected")
        photo_frame = ctk.CTkFrame(form_container, fg_color="#f1f5f9", height=220, corner_radius=10, border_width=1, border_color="#cbd5e1")
        photo_frame.pack(fill="x", padx=25, pady=10)
        photo_frame.pack_propagate(False)
        
        photo_label = ctk.CTkLabel(photo_frame, text="No photo selected", font=("Segoe UI", 12))
        photo_label.pack(expand=True, fill="both")
        
        photo_image_var = tk.StringVar()
        
        def select_photo():
            file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")])
            if file_path:
                photo_path_var.set(file_path)
                photo_image_var.set(file_path)
                try:
                    img = Image.open(file_path)
                    img.thumbnail((500, 180), Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=img, size=img.size)
                    photo_label.configure(image=ctk_img, text="")
                    photo_label.image = ctk_img
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to load image: {e}")
        
        def remove_photo():
            photo_path_var.set("No photo selected")
            photo_image_var.set("")
            photo_label.configure(image=None, text="No photo selected")
            photo_label.image = None
        
        photo_btn_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        photo_btn_frame.pack(fill="x", padx=25, pady=5)
        
        ctk.CTkButton(photo_btn_frame, text="Upload Photo", font=("Segoe UI", 12), fg_color="#3b82f6", hover_color="#2563eb", height=35, command=select_photo).pack(side="left", padx=5, expand=True, fill="x")
        ctk.CTkButton(photo_btn_frame, text="Remove Photo", font=("Segoe UI", 12), fg_color="#ef4444", hover_color="#dc2626", height=35, command=remove_photo).pack(side="left", padx=5, expand=True, fill="x")
        
        photo_caption_entry = create_entry(form_container, "Photo Caption:")

        def save_product():
            if not ent_name.get() or not combo_cat.get():
                messagebox.showwarning("Warning", "Please fill in Name and Category.")
                return
            
            product_data = {
                'name': ent_name.get(),
                'category': combo_cat.get(),
                'description': ent_desc.get("1.0", tk.END).strip()
            }
            
            if combo_cat.get() == "Apparel & Uniforms":
                product_data['quantity'] = 0
            else:
                try:
                    product_data['quantity'] = int(stock_data['ent_quantity'].get() or 0)
                except ValueError:
                    messagebox.showwarning("Warning", "Quantity must be a number.")
                    return
            
            if self.controller.db.add_product(product_data):
                new_products = self.controller.db.fetch_supplies()
                if not new_products:
                    messagebox.showerror("Error", "Failed to retrieve product ID.")
                    return
                new_product_id = max([p['item_id'] for p in new_products])
                
                if combo_cat.get() == "Apparel & Uniforms" and stock_data['size_entries']:
                    try:
                        size_data = {
                            'xs': int(stock_data['size_entries']['xs'].get() or 0),
                            's': int(stock_data['size_entries']['s'].get() or 0),
                            'm': int(stock_data['size_entries']['m'].get() or 0),
                            'l': int(stock_data['size_entries']['l'].get() or 0),
                            'xl': int(stock_data['size_entries']['xl'].get() or 0),
                            'xxl': int(stock_data['size_entries']['xxl'].get() or 0)
                        }
                        self.controller.db.add_size_stock(new_product_id, size_data)
                    except ValueError:
                        messagebox.showwarning("Warning", "Stock quantities must be numbers.")
                
                if photo_image_var.get():
                    caption = photo_caption_entry.get()
                    if not self.controller.db.add_product_photo(new_product_id, photo_image_var.get(), caption):
                        messagebox.showwarning("Warning", "Product added but photo upload failed.")
                
                messagebox.showinfo("Success", "Product added successfully!")
                modal.destroy()
                self.load_supplies()
            else:
                messagebox.showerror("Error", "Failed to add product.")

        ctk.CTkButton(scroll_frame, text="Save Product", fg_color="#22c55e", hover_color="#16a34a", 
                      font=("Segoe UI", 16, "bold"), height=55, command=save_product).pack(pady=30, padx=30, fill="x")

    def open_edit_product_window(self, item_id=None):
        """Creates a pop-up to edit an existing product with photo management."""
        if item_id is None:
             selected = self.supplies_tree.selection()
             if not selected:
                 messagebox.showwarning("Warning", "Please select a product to edit.")
                 return
             row_data = self.supplies_tree.item(selected[0])['values']
             item_id = row_data[0]

        supplies = self.controller.db.fetch_supplies()
        product = next((p for p in supplies if p['item_id'] == item_id), None)
        if not product:
            messagebox.showerror("Error", "Product not found.")
            return

        name = product['name']
        category = product['category']
        quantity = product['quantity']
        
        modal = ctk.CTkToplevel(self)
        modal.title(f"Edit Product (ID: {item_id})")
        modal.geometry("650x750") 
        modal.grab_set()
        modal.attributes('-topmost', True)
        modal.configure(fg_color="#f8fafc")

        scroll_frame = ctk.CTkScrollableFrame(modal, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(scroll_frame, text="Update Product Details", font=("Segoe UI", 20, "bold"), text_color="#1e40af").pack(pady=(10, 20))
        
        form_container = ctk.CTkFrame(scroll_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        form_container.pack(fill="x", padx=10, pady=(0, 20))

        def create_entry(parent, label_text, default_val=""):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.pack(fill="x", padx=25, pady=8)
            ctk.CTkLabel(frame, text=label_text, width=120, anchor="w", font=("Segoe UI", 12, "bold"), text_color="#1f2937").pack(side="left")
            entry = ctk.CTkEntry(frame, height=36, font=("Segoe UI", 12))
            if default_val and default_val != "N/A":
                entry.insert(0, str(default_val))
            entry.pack(side="left", fill="x", expand=True)
            return entry

        ent_name = create_entry(form_container, "Product Name:", name)
        
        desc_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        desc_frame.pack(fill="x", padx=25, pady=8)
        ctk.CTkLabel(desc_frame, text="Description:", width=120, anchor="nw", font=("Segoe UI", 12, "bold"), text_color="#1f2937").pack(side="left", pady=5)
        ent_desc = ctk.CTkTextbox(desc_frame, height=80, font=("Segoe UI", 12))
        ent_desc.pack(side="left", fill="x", expand=True)
        
        if product.get('description'):
            ent_desc.insert("1.0", product['description'])
        
        frame_cat = ctk.CTkFrame(form_container, fg_color="transparent")
        frame_cat.pack(fill="x", padx=25, pady=8)
        ctk.CTkLabel(frame_cat, text="Category:", width=120, anchor="w", font=("Segoe UI", 12, "bold"), text_color="#1f2937").pack(side="left")
        combo_cat = ctk.CTkComboBox(frame_cat, values=["Apparel & Uniforms", "Student IDs & Accessories", 
                                                      "Testing & Stationery", "School Merchandise"], 
                                 state="readonly", height=36, font=("Segoe UI", 12))
        combo_cat.set(category)
        combo_cat.pack(side="left", fill="x", expand=True)
        

        stock_frame = ctk.CTkFrame(form_container, fg_color="#f8fafc", corner_radius=8)
        stock_frame.pack(fill="x", padx=25, pady=15)
        
        size_entries = {}
        ent_quantity_normal = None
        
        def render_stock_fields(cat):
            nonlocal size_entries, ent_quantity_normal
            for widget in stock_frame.winfo_children():
                widget.destroy()
            size_entries.clear()
            
            if cat == "Apparel & Uniforms":
                ctk.CTkLabel(stock_frame, text="Size Stocks", font=("Segoe UI", 13, "bold"), text_color="#1e40af").pack(pady=(10, 5))
                size_stock = self.controller.db.fetch_size_stock(item_id)
                
                grid_frame = ctk.CTkFrame(stock_frame, fg_color="transparent")
                grid_frame.pack(fill="x", pady=5, padx=10)
                
                for i, size in enumerate(["XS", "S", "M", "L", "XL", "XXL"]):
                    r, c = i // 2, i % 2
                    frame = ctk.CTkFrame(grid_frame, fg_color="transparent")
                    frame.grid(row=r, column=c, padx=15, pady=5, sticky="ew")
                    ctk.CTkLabel(frame, text=f"{size}:", width=40, anchor="w", font=("Segoe UI", 12, "bold")).pack(side="left")
                    entry = ctk.CTkEntry(frame, width=80, height=32)
                    qty_val = str(size_stock.get(size.lower(), 0)) if size_stock else "0"
                    entry.insert(0, qty_val)
                    entry.pack(side="left", padx=5)
                    size_entries[size.lower()] = entry
                ent_quantity_normal = None
            else:
                frame_qty = ctk.CTkFrame(stock_frame, fg_color="transparent")
                frame_qty.pack(fill="x", pady=15, padx=15)
                ctk.CTkLabel(frame_qty, text="Quantity:", width=100, anchor="w", font=("Segoe UI", 12, "bold")).pack(side="left")
                ent_quantity_normal = ctk.CTkEntry(frame_qty, height=36)
                ent_quantity_normal.insert(0, str(quantity))
                ent_quantity_normal.pack(side="left", fill="x", expand=True)

        render_stock_fields(category)
        combo_cat.configure(command=render_stock_fields)
        
        ctk.CTkLabel(form_container, text="Product Photo", font=("Segoe UI", 14, "bold"), text_color="#1e40af").pack(pady=(15, 5))
        
        photo_path_var = tk.StringVar(value="")
        photo_frame = ctk.CTkFrame(form_container, fg_color="#f1f5f9", height=200, corner_radius=8, border_width=1, border_color="#cbd5e1")
        photo_frame.pack(fill="x", padx=25, pady=5)
        photo_frame.pack_propagate(False)
        
        photo_label = ctk.CTkLabel(photo_frame, text="Loading photo...")
        photo_label.pack(expand=True, fill="both")
        
        existing_photo = self.controller.db.fetch_product_photo(item_id)
        if existing_photo and existing_photo.get('url'):
            try:
                img = Image.open(existing_photo['url'])
                img = ImageOps.fit(img, (500, 180), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, size=(500, 180))
                photo_label.configure(image=ctk_img, text="")
                photo_label.image = ctk_img
                photo_path_var.set(existing_photo['url'])
            except:
                photo_label.configure(text="No photo available")
        else:
            photo_label.configure(text="No photo available")
        
        photo_image_var = tk.StringVar()
        
        def select_photo():
            file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")])
            if file_path:
                photo_path_var.set(file_path)
                photo_image_var.set(file_path)
                try:
                    img = Image.open(file_path)
                    img = ImageOps.fit(img, (500, 180), Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=img, size=(500, 180))
                    photo_label.configure(image=ctk_img, text="")
                    photo_label.image = ctk_img
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to load image: {e}")
        
        def remove_photo():
            photo_path_var.set("")
            photo_image_var.set("")
            photo_label.configure(image=None, text="No photo available")
            photo_label.image = None
        
        photo_btn_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        photo_btn_frame.pack(fill="x", padx=25, pady=10)
        ctk.CTkButton(photo_btn_frame, text="Update Photo", fg_color="#3b82f6", hover_color="#2563eb", height=36, command=select_photo).pack(side="left", padx=5, expand=True, fill="x")
        ctk.CTkButton(photo_btn_frame, text="Remove Photo", fg_color="#ef4444", hover_color="#dc2626", height=36, command=remove_photo).pack(side="left", padx=5, expand=True, fill="x")
        
        photo_caption_entry = create_entry(form_container, "Photo Caption:")
        if existing_photo and existing_photo.get('caption'):
            photo_caption_entry.delete(0, tk.END)
            photo_caption_entry.insert(0, existing_photo['caption'])
        
        def save_updates():
            product_data = {
                'name': ent_name.get(),
                'category': combo_cat.get(),
                'description': ent_desc.get("1.0", tk.END).strip()
            }
            
            if combo_cat.get() == "Apparel & Uniforms":
                product_data['quantity'] = 0
            else:
                product_data['quantity'] = ent_quantity_normal.get() if ent_quantity_normal else 0
            
            if self.controller.db.update_product(item_id, product_data):
                if combo_cat.get() == "Apparel & Uniforms" and size_entries:
                    size_data = {
                        'xs': int(size_entries['xs'].get() or 0),
                        's': int(size_entries['s'].get() or 0),
                        'm': int(size_entries['m'].get() or 0),
                        'l': int(size_entries['l'].get() or 0),
                        'xl': int(size_entries['xl'].get() or 0),
                        'xxl': int(size_entries['xxl'].get() or 0)
                    }
                    self.controller.db.update_size_stock(item_id, size_data)
                
                if photo_image_var.get():
                    caption = photo_caption_entry.get()
                    self.controller.db.update_product_photo(item_id, photo_image_var.get(), caption)
                elif photo_path_var.get() == "":
                    self.controller.db.delete_product_photo(item_id)
                
                messagebox.showinfo("Success", "Product updated successfully!")
                modal.destroy()
                self.load_supplies()
            else:
                messagebox.showerror("Error", "Failed to update product.")

        ctk.CTkButton(scroll_frame, text="💾 Save Updates", fg_color="#f59e0b", hover_color="#d97706", 
                      font=("Segoe UI", 15, "bold"), height=50, command=save_updates).pack(pady=(10, 30), padx=10, fill="x")

    def delete_product(self):
        """Deletes the selected product from the database."""
        selected = self.supplies_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a product to delete.")
            return
            
        row_data = self.supplies_tree.item(selected[0])['values']
        item_id = row_data[0]
        name = row_data[1]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to permanently delete '{name}'?"):
            if self.controller.db.delete_product(item_id):
                messagebox.showinfo("Success", "Product deleted.")
                self.load_supplies()
            else:
                messagebox.showerror("Error", "Failed to delete product.")

    def view_item_details(self, event):
        """Opens a window to view detailed item information with photo on double-click."""
        selected = self.supplies_tree.selection()
        if not selected:
            return
            
        row_data = self.supplies_tree.item(selected[0])['values']
        item_id, name, category, size_or_info, quantity = row_data
        
        detail_window = ctk.CTkToplevel(self)
        detail_window.title(f"Item Details - {name}")
        detail_window.geometry("600x650")
        detail_window.grab_set()
        detail_window.attributes('-topmost', True)
        
        info_frame = ctk.CTkFrame(detail_window, fg_color="transparent")
        info_frame.pack(fill="x", padx=30, pady=20)
        
        ctk.CTkLabel(info_frame, text=f"Item ID: {item_id}", font=("Arial", 12), text_color="gray").pack(anchor="w")
        ctk.CTkLabel(info_frame, text=name, font=("Arial", 24, "bold")).pack(anchor="w", pady=(0, 5))
        ctk.CTkLabel(info_frame, text=category, font=("Arial", 14), text_color="#3b82f6").pack(anchor="w")
        
        products = self.controller.db.fetch_supplies()
        product = next((p for p in products if p['item_id'] == item_id), None)
        if product and product.get('description'):
            ctk.CTkLabel(info_frame, text="Description:", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 2))
            ctk.CTkLabel(info_frame, text=product['description'], font=("Arial", 13), wraplength=540, justify="left").pack(anchor="w")
        
        if category == "Apparel & Uniforms":
            size_stock = self.controller.db.fetch_size_stock(item_id)
            if size_stock:
                ctk.CTkLabel(info_frame, text="Size Breakdown:", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 5))
                
                size_grid = ctk.CTkFrame(info_frame, fg_color="transparent")
                size_grid.pack(fill="x")
                
                for i, size in enumerate(["XS", "S", "M", "L", "XL", "XXL"]):
                    r, c = i // 3, i % 3
                    qty = size_stock.get(size.lower(), 0)
                    ctk.CTkLabel(size_grid, text=f"{size}: {qty}", font=("Arial", 13), width=100, anchor="w").grid(row=r, column=c, pady=2)
                
                total = sum([size_stock.get(s, 0) or 0 for s in ['xs', 's', 'm', 'l', 'xl', 'xxl']])
                qty_color = "#ef4444" if total == 0 else ("#f59e0b" if total <= 10 else "#10b981")
                ctk.CTkLabel(info_frame, text=f"Total Stock: {total}", font=("Arial", 14, "bold"), text_color=qty_color).pack(anchor="w", pady=10)
        else:
            qty_color = "#ef4444" if quantity == 0 else ("#f59e0b" if quantity <= 10 else "#10b981")
            ctk.CTkLabel(info_frame, text=f"Quantity Available: {quantity}", font=("Arial", 16, "bold"), text_color=qty_color).pack(anchor="w", pady=15)
        
        ctk.CTkLabel(detail_window, text="Product Photo", font=("Arial", 16, "bold")).pack(pady=(10, 5))
        
        photo_frame = ctk.CTkFrame(detail_window, fg_color="#f3f4f6", height=250)
        photo_frame.pack(fill="x", padx=30, pady=5)
        photo_frame.pack_propagate(False)
        
        photo_label = ctk.CTkLabel(photo_frame, text="No photo available")
        photo_label.pack(expand=True, fill="both")
    
        photo_data = self.controller.db.fetch_product_photo(item_id)
        if photo_data and photo_data.get('url'):
            try:
                img = Image.open(photo_data['url'])
                img.thumbnail((540, 230), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, size=img.size)
                photo_label.configure(image=ctk_img, text="")
                photo_label.image = ctk_img
                
                # Display caption if available
                if photo_data.get('caption'):
                    ctk.CTkLabel(detail_window, text=f"Caption: {photo_data['caption']}", 
                                            font=("Arial", 12), text_color="gray").pack(pady=5)
            except:
                photo_label.configure(text="Failed to load photo")

    def build_requests_tab(self):
        """Builds the table to view and manage supply requests."""
        
        search_frame = ctk.CTkFrame(self.tab_requests, fg_color="#f8f9fa", corner_radius=10)
        search_frame.pack(fill="x", padx=20, pady=15)
        
        search_inner = ctk.CTkFrame(search_frame, fg_color="transparent")
        search_inner.pack(fill="both", padx=15, pady=12)
        
        ctk.CTkLabel(search_inner, text="🔍 Search:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 8))
        self.request_search_var = tk.StringVar()
        search_entry = ctk.CTkEntry(search_inner, textvariable=self.request_search_var, width=220, height=35)
        search_entry.pack(side="left", padx=5)

        legend_frame = ctk.CTkFrame(search_inner, fg_color="transparent")
        legend_frame.pack(side="right", padx=10)
        ctk.CTkLabel(legend_frame, text="Legend:", font=("Segoe UI", 11, "bold")).pack(side="left", padx=5)
        ctk.CTkLabel(legend_frame, text="Pending", fg_color="#fee2e2", text_color="black", corner_radius=4, padx=5).pack(side="left", padx=2)
        ctk.CTkLabel(legend_frame, text="Approved", fg_color="#fef08a", text_color="black", corner_radius=4, padx=5).pack(side="left", padx=2)
        ctk.CTkLabel(legend_frame, text="Completed", fg_color="#dcfce7", text_color="black", corner_radius=4, padx=5).pack(side="left", padx=2)
        ctk.CTkLabel(legend_frame, text="Waiting Stock", fg_color="#ffedd5", text_color="black", corner_radius=4, padx=5).pack(side="left", padx=2)

        self.current_req_tab = ctk.StringVar(value="All")
        self.request_filter_seg = ctk.CTkSegmentedButton(
            self.tab_requests, 
            values=["All", "Pending", "Approved", "Waiting Stock", "Completed"],
            variable=self.current_req_tab,
            command=self.on_request_tab_change,
            height=35,
            font=("Segoe UI", 12, "bold"),
            selected_color="#3b82f6",
            selected_hover_color="#2563eb"
        )
        self.request_filter_seg.pack(fill="x", padx=20, pady=(0, 10))

        self.summary_counts_frame = ctk.CTkFrame(self.tab_requests, fg_color="white", corner_radius=8, border_width=1, border_color="#e5e7eb")
        self.summary_counts_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.lbl_count_pending = ctk.CTkLabel(self.summary_counts_frame, text="🔴 Pending: 0", font=("Segoe UI", 12, "bold"), text_color="#ef4444")
        self.lbl_count_pending.pack(side="left", expand=True, pady=8)

        self.lbl_count_approved = ctk.CTkLabel(self.summary_counts_frame, text="🟡 Approved: 0", font=("Segoe UI", 12, "bold"), text_color="#eab308")
        self.lbl_count_approved.pack(side="left", expand=True, pady=8)

        self.lbl_count_waiting = ctk.CTkLabel(self.summary_counts_frame, text="🟠 Waiting Stock: 0", font=("Segoe UI", 12, "bold"), text_color="#f97316")
        self.lbl_count_waiting.pack(side="left", expand=True, pady=8)

        self.lbl_count_completed = ctk.CTkLabel(self.summary_counts_frame, text="🟢 Completed: 0", font=("Segoe UI", 12, "bold"), text_color="#22c55e")
        self.lbl_count_completed.pack(side="left", expand=True, pady=8)

        btn_frame = ctk.CTkFrame(self.tab_requests, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=(0, 20), padx=20)
        
        left_btn_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        left_btn_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(left_btn_frame, text="✓ Approve", fg_color="#3b82f6", hover_color="#2563eb", width=110, height=38, font=("Segoe UI", 11, "bold"), command=self.approve_request).pack(side="left", padx=4)
        ctk.CTkButton(left_btn_frame, text="📦 Distribute", fg_color="#22c55e", hover_color="#16a34a", width=120, height=38, font=("Segoe UI", 11, "bold"), command=self.mark_as_distributed).pack(side="left", padx=4)
        ctk.CTkButton(left_btn_frame, text="✏️ Edit", fg_color="#f59e0b", hover_color="#d97706", width=80, height=38, font=("Segoe UI", 11, "bold"), command=self.edit_request_window).pack(side="left", padx=4)
        
        mid_btn_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        mid_btn_frame.pack(side="left", fill="x")
        
        ctk.CTkButton(mid_btn_frame, text="❌ Cancel", fg_color="#ef4444", hover_color="#dc2626", width=80, height=38, font=("Segoe UI", 11, "bold"), command=self.cancel_request_window).pack(side="left", padx=4)
        ctk.CTkButton(mid_btn_frame, text="💬 Notify", fg_color="#8b5cf6", hover_color="#7c3aed", width=90, height=38, font=("Segoe UI", 11, "bold"), command=self.notify_student_window).pack(side="left", padx=4)
        
        ctk.CTkButton(btn_frame, text="🔄 Refresh", width=110, height=38, font=("Segoe UI", 11, "bold"), command=self.load_requests).pack(side="right", padx=4)

        tree_container = ctk.CTkFrame(self.tab_requests)
        tree_container.pack(side="top", fill="both", expand=True, pady=10, padx=20)
        
        columns = ("request_id", "student_id", "student_name", "college", "dept", "item_name", "quantity", "size", "status", "requested_date")
        self.requests_tree = ttk.Treeview(tree_container, columns=columns, show="headings", height=20)
        
        self.requests_tree.tag_configure('Pending', background='#fee2e2', foreground='#000000')
        self.requests_tree.tag_configure('Approved', background='#fef08a', foreground='#000000')
        self.requests_tree.tag_configure('Completed', background='#dcfce7', foreground='#000000')
        self.requests_tree.tag_configure('Waiting Stock', background='#ffedd5', foreground='#000000')

        self.requests_tree.heading("request_id", text="ID")
        self.requests_tree.heading("student_id", text="Student ID")
        self.requests_tree.heading("student_name", text="👤 Student Name")
        self.requests_tree.heading("college", text="🏫 College")
        self.requests_tree.heading("dept", text="📚 Department")
        self.requests_tree.heading("item_name", text="Item")
        self.requests_tree.heading("quantity", text="Qty")
        self.requests_tree.heading("size", text="Size")
        self.requests_tree.heading("status", text="Status")
        self.requests_tree.heading("requested_date", text="Date")
        
        self.requests_tree.column("request_id", width=40)
        self.requests_tree.column("student_id", width=90)
        self.requests_tree.column("student_name", width=140)
        self.requests_tree.column("college", width=120)
        self.requests_tree.column("dept", width=120)
        self.requests_tree.column("item_name", width=130)
        self.requests_tree.column("quantity", width=50)
        self.requests_tree.column("size", width=70)
        self.requests_tree.column("status", width=100)
        self.requests_tree.column("requested_date", width=110)
        
        requests_scroll = ctk.CTkScrollbar(tree_container, orientation="vertical", command=self.requests_tree.yview)
        self.requests_tree.configure(yscroll=requests_scroll.set)
        
        self.requests_tree.pack(side="left", fill="both", expand=True)
        requests_scroll.pack(side="right", fill="y")
        
        self.request_search_var.trace("w", lambda *args: self.filter_requests())
        
        self.load_requests()

    def load_requests(self):
        """Forces the table and counters to refresh with the latest database data."""
        self.filter_requests()

    def filter_requests(self):
        """Filters the requests table, updates summary counts, and repopulates the list."""
        if not hasattr(self, 'requests_tree'):
            return

        search_term = self.request_search_var.get().lower()
        status_filter = self.current_req_tab.get() 
        
        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)
        
        requests = self.controller.db.fetch_all_supply_requests()

        if hasattr(self, 'lbl_count_pending'):
            p_count = sum(1 for r in requests if r['status'] == 'Pending')
            a_count = sum(1 for r in requests if r['status'] == 'Approved')
            w_count = sum(1 for r in requests if r['status'] == 'Waiting Stock')
            c_count = sum(1 for r in requests if r['status'] == 'Completed')

            self.lbl_count_pending.configure(text=f"🔴 Pending: {p_count}")
            self.lbl_count_approved.configure(text=f"🟡 Approved: {a_count}")
            self.lbl_count_waiting.configure(text=f"🟠 Waiting Stock: {w_count}")
            self.lbl_count_completed.configure(text=f"🟢 Completed: {c_count}")

        for req in requests:
            student_name = f"{req['first_name']} {req['last_name']}"
            item_name = req['name']
            status = req['status']
            size = req.get('size_requested', 'N/A')
            if size is None: size = 'N/A'
            
            student_id_num = req.get('student_num', 'N/A')
            college = req.get('department', 'N/A')
            dept = req.get('course', 'N/A')
            
            if (search_term in student_name.lower() or search_term in item_name.lower() or search_term in str(student_id_num).lower()) and \
               (status_filter == "All" or status == status_filter):
                
                self.requests_tree.insert("", "end", values=(
                    req['request_id'],
                    student_id_num,
                    student_name,
                    college,
                    dept,
                    item_name,
                    req['quantity_requested'],
                    size,
                    status,
                    req['requested_date']
                ), tags=(status,))

    def on_request_tab_change(self, value):
        """Updates the active tab status and refreshes the table."""
        self.filter_requests()

    def mark_as_distributed(self):
        selected = self.requests_tree.selection()
        if not selected: return messagebox.showwarning("Warning", "Please select a request.")
        
        row_data = self.requests_tree.item(selected[0])['values']
        request_id = row_data[0]
        status = row_data[8]

        if status != 'Approved': return messagebox.showwarning("Warning", "Only approved requests can be distributed. 'Waiting Stock' items cannot be distributed yet.")
        
        req_data = next((r for r in self.controller.db.fetch_all_supply_requests() if r['request_id'] == request_id), None)
        if not req_data: return
        
        dist_win = ctk.CTkToplevel(self)
        dist_win.title("Distribution Details")
        dist_win.geometry("500x700")
        dist_win.grab_set()
        
        scroll = ctk.CTkScrollableFrame(dist_win, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(scroll, text=f"Distribute to {req_data['first_name']}", font=("Segoe UI", 18, "bold")).pack(pady=(0, 20))
        
        qty_entry = ctk.CTkEntry(scroll, placeholder_text="Quantity Given")
        qty_entry.insert(0, str(req_data['quantity_requested']))
        ctk.CTkLabel(scroll, text="Quantity Given:", anchor="w").pack(fill="x")
        qty_entry.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(scroll, text="Mode of Payment *:", anchor="w").pack(fill="x")
        mop_combo = ctk.CTkComboBox(scroll, values=["in-counter", "online payment", "others"], state="readonly")
        mop_combo.pack(fill="x", pady=(0, 15))
        
        ref_entry = ctk.CTkEntry(scroll, placeholder_text="Reference Number *")
        ctk.CTkLabel(scroll, text="Reference Number *:", anchor="w").pack(fill="x")
        ref_entry.pack(fill="x", pady=(0, 15))
        
        amt_entry = ctk.CTkEntry(scroll, placeholder_text="Payment Amount *")
        ctk.CTkLabel(scroll, text="Payment Amount *:", anchor="w").pack(fill="x")
        amt_entry.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(scroll, text="Receiver:", anchor="w").pack(fill="x")
        rec_combo = ctk.CTkComboBox(scroll, values=["student-itself", "someone else", "others"], state="readonly")
        rec_combo.pack(fill="x", pady=(0, 15))
        
        img1_var = tk.StringVar()
        img2_var = tk.StringVar()
        
        def pick_file(var, btn):
            path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png *.jpeg")])
            if path:
                var.set(path)
                btn.configure(text="Selected: " + path.split("/")[-1])

        btn_img1 = ctk.CTkButton(scroll, text="Attach Image 1 (Optional)", fg_color="#64748b", command=lambda: pick_file(img1_var, btn_img1))
        btn_img1.pack(fill="x", pady=5)
        
        btn_img2 = ctk.CTkButton(scroll, text="Attach Image 2 (Optional)", fg_color="#64748b", command=lambda: pick_file(img2_var, btn_img2))
        btn_img2.pack(fill="x", pady=(5, 25))

        def confirm():
            if not mop_combo.get() or not ref_entry.get().strip() or not amt_entry.get().strip():
                messagebox.showerror("Error", "MOP, Reference No, and Payment Amount are required.")
                return
            try:
                qty = int(qty_entry.get())
                amt = float(amt_entry.get())
                if self.controller.db.create_distribution(request_id, req_data['student_id'], req_data['item_id'], qty, mop_combo.get(), ref_entry.get(), amt, rec_combo.get(), img1_var.get(), img2_var.get()):
                    messagebox.showinfo("Success", "Distributed successfully!")
                    dist_win.destroy()
                    self.load_requests()
                    if hasattr(self, 'load_distributions'): self.load_distributions()
            except ValueError:
                messagebox.showerror("Error", "Quantity and Amount must be valid numbers.")

        ctk.CTkButton(scroll, text="Confirm Distribution", fg_color="#22c55e", height=45, font=("Segoe UI", 12, "bold"), command=confirm).pack(fill="x")

    def approve_request(self):
        """Approves a selected supply request and refreshes the table."""
        selected = self.requests_tree.selection()
        if not selected: return messagebox.showwarning("Warning", "Please select a request.")
        
        row_data = self.requests_tree.item(selected[0])['values']
        request_id = row_data[0]
        status = row_data[8]
        
        if status in ['Completed', 'Cancelled']: 
            return messagebox.showwarning("Warning", f"Cannot approve a {status.lower()} request.")

        success, result_status = self.controller.db.approve_supply_request(request_id)
        if success:
            if result_status == "Waiting Stock":
                messagebox.showwarning("Waiting Stock", "Request approved, but item is OUT OF STOCK.\nMoved to 'Waiting Stock' and student has been notified.")
            else:
                messagebox.showinfo("Success", "Request Approved! Ready for distribution.")
                
            self.load_requests()
            self.update_idletasks()
        else:
            messagebox.showerror("Error", f"Failed to approve: {result_status}")

    def edit_request_window(self):
        """Opens window to edit a request."""
        selected = self.requests_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a request.")
            return
            
        row_data = self.requests_tree.item(selected[0])['values']
        request_id = int(row_data[0]) # FIXED: Cast to integer to ensure matching
        
        all_requests = self.controller.db.fetch_all_supply_requests()
        req = next((r for r in all_requests if r['request_id'] == request_id), None)
        
        if not req: return

        modal = ctk.CTkToplevel(self)
        modal.title(f"Edit Request #{request_id}")
        modal.geometry("600x800")
        modal.grab_set()
        modal.attributes('-topmost', True)

        scrollable_frame = ctk.CTkScrollableFrame(modal, fg_color="transparent")
        scrollable_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(scrollable_frame, text="Edit Supply Request", font=("Arial", 20, "bold")).pack(pady=10)

        photo_data = self.controller.db.fetch_product_photo(req['item_id'])
        
        # FIXED: Changed 'photo_url' to 'url' to match your database schema
        if photo_data and photo_data.get('url'):
            try:
                # Check if file exists
                if os.path.exists(photo_data['url']):
                    img = Image.open(photo_data['url'])
                    img.thumbnail((300, 300))
                    ctk_img = ctk.CTkImage(light_image=img, size=img.size)
                    img_label = ctk.CTkLabel(scrollable_frame, image=ctk_img, text="")
                    img_label.image = ctk_img  # Keep reference
                    img_label.pack(pady=10)
                else:
                    ctk.CTkLabel(scrollable_frame, text="[Photo file not found]", text_color="gray").pack(pady=10)
            except Exception as e:
                print(f"Error loading image: {e}")
                ctk.CTkLabel(scrollable_frame, text="[Image Load Error]", text_color="gray").pack(pady=10)
        else:
            ctk.CTkLabel(scrollable_frame, text="[No Image Available]", text_color="gray", font=("Arial", 12, "italic")).pack(pady=10)

        stock_frame = ctk.CTkFrame(scrollable_frame)
        stock_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(stock_frame, text="Inventory Stock Status", font=("Arial", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 5))
        
        all_items = self.controller.db.fetch_supplies()
        item_data = next((i for i in all_items if i['item_id'] == req['item_id']), None)
        
        if item_data:
            ctk.CTkLabel(stock_frame, text=f"Total General Stock: {item_data['quantity']}", font=("Arial", 12, "bold")).pack(anchor="w", padx=15)
        
        size_stocks = self.controller.db.fetch_size_stock(req['item_id'])
        if size_stocks:
            ctk.CTkLabel(stock_frame, text="Stock by Size:", font=("Arial", 12, "underline")).pack(anchor="w", padx=15, pady=(5,0))
            for i, (size_key, label) in enumerate([('xs', 'XS'), ('s', 'S'), ('m', 'M'), ('l', 'L'), ('xl', 'XL'), ('xxl', 'XXL')]):
                qty = size_stocks.get(size_key, 0) or 0
                ctk.CTkLabel(stock_frame, text=f"  • {label}: {qty} available", font=("Arial", 11)).pack(anchor="w", padx=25)
        elif req['category'] in ["Apparel & Uniforms", "School Merchandise"]:
            ctk.CTkLabel(stock_frame, text="No specific size stock recorded.", text_color="#ef4444", font=("Arial", 11)).pack(anchor="w", padx=15, pady=5)

        form_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent")
        form_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(form_frame, text="Quantity Requested:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 0))
        qty_var = tk.IntVar(value=req['quantity_requested'])
        qty_spinbox = tk.Spinbox(form_frame, from_=1, to=1000, textvariable=qty_var, font=("Arial", 12))
        qty_spinbox.pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="Size Requested:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 0))
        size_var = tk.StringVar(value=req['size_requested'] or "")
        sizes = ["", "XS", "S", "M", "L", "XL", "XXL"]
        ctk.CTkComboBox(form_frame, variable=size_var, values=sizes, state="readonly").pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="Notes:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 0))
        notes_text = ctk.CTkTextbox(form_frame, height=100)
        notes_text.insert("1.0", req['notes'] or "")
        notes_text.pack(fill="x", pady=5)

        def save_edits():
            if self.controller.db.edit_supply_request(request_id, qty_var.get(), size_var.get(), notes_text.get("1.0", "end-1c")):
                messagebox.showinfo("Success", "Request updated.")
                modal.destroy()
                self.load_requests()
            else:
                messagebox.showerror("Error", "Failed to update request.")

        ctk.CTkButton(scrollable_frame, text="Save Changes", fg_color="#22c55e", hover_color="#16a34a", 
                      font=("Arial", 14, "bold"), height=45, command=save_edits).pack(pady=30, padx=10, fill="x")

    def cancel_request_window(self):
        """Opens a modal to cancel a request with a reason and refreshes the table."""
        selected = self.requests_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a request.")
            return
            
        row_data = self.requests_tree.item(selected[0])['values']
        request_id = row_data[0]
        status = row_data[8]
        
        if status == 'Completed':
            messagebox.showwarning("Warning", "Cannot cancel a completed request.")
            return

        reason = ctk.CTkInputDialog(text="Enter cancellation reason:", title="Cancel Request").get_input()
        if reason:
            if self.controller.db.cancel_supply_request(request_id, reason):
                messagebox.showinfo("Success", "Request cancelled successfully.")
                # FORCE REFRESH AFTER ACTION
                self.load_requests()
                self.update_idletasks()
            else:
                messagebox.showerror("Error", "Failed to cancel request.")

    def notify_student_window(self):
        """Sends a custom notification to the student using a proper modal."""
        selected = self.requests_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a request.")
            return
            
        request_id = self.requests_tree.item(selected[0])['values'][0]
        
        all_requests = self.controller.db.fetch_all_supply_requests()
        req = next((r for r in all_requests if r['request_id'] == request_id), None)
        if not req: return

        notif_win = ctk.CTkToplevel(self)
        notif_win.title("Notify Student")
        notif_win.geometry("550x400")
        notif_win.grab_set()
        notif_win.attributes('-topmost', True)
        
        ctk.CTkLabel(notif_win, text=f"Send Message to {req['first_name']}", font=("Segoe UI", 18, "bold")).pack(pady=(25, 10))
        ctk.CTkLabel(notif_win, text="Enter your notification message below:", text_color="gray").pack(pady=(0, 15))
        
        msg_box = ctk.CTkTextbox(notif_win, width=450, height=180, font=("Segoe UI", 13))
        msg_box.pack(pady=10, padx=20)
        
        def send_msg():
            message = msg_box.get("1.0", tk.END).strip()
            if not message:
                messagebox.showwarning("Warning", "Message cannot be empty.")
                return
            if self.controller.db.send_notification(req['user_id'], message, "Admin Message"):
                messagebox.showinfo("Success", "Notification sent.")
                notif_win.destroy()
            else:
                messagebox.showerror("Error", "Failed to send notification.")
                
        ctk.CTkButton(notif_win, text="💬 Send Notification", fg_color="#8b5cf6", hover_color="#7c3aed", 
                      height=40, font=("Segoe UI", 12, "bold"), command=send_msg).pack(pady=20)

    def build_distribution_tab(self):
        """Builds the table to view distribution tracking."""
        # 1. Search & Filter Frame (MUST BE DEFINED FIRST)
        search_frame = ctk.CTkFrame(self.tab_distribution, fg_color="#f8f9fa", corner_radius=10)
        search_frame.pack(fill="x", padx=20, pady=15)
        
        search_inner = ctk.CTkFrame(search_frame, fg_color="transparent")
        search_inner.pack(fill="both", padx=15, pady=12)

        ctk.CTkLabel(search_inner, text="🔍 Search:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 8))
        self.dist_search_var = tk.StringVar()
        self.dist_search_var.trace("w", lambda *args: self.filter_distributions())
        search_entry = ctk.CTkEntry(search_inner, textvariable=self.dist_search_var, width=220, height=35,
                                   placeholder_text="Search by name or ID...")
        search_entry.pack(side="left", padx=5)

        self.dist_tabs = ctk.CTkTabview(self.tab_distribution, height=40, command=self.on_dist_tab_change)
        self.dist_tabs.pack(fill="x", padx=20, pady=(10, 0))
        self.dist_tabs.add("History")
        self.dist_tabs.add("Archives")

        self.dist_tabs._segmented_button.configure(font=("Segoe UI", 15, "bold"))
        
        self.current_dist_tab = "History"
        
        btn_frame = ctk.CTkFrame(self.tab_distribution, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=(0, 20), padx=20)

        left_btn_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        left_btn_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(left_btn_frame, text="✏️ Edit Record", fg_color="#f59e0b", hover_color="#d97706", width=130, height=38, font=("Segoe UI", 11, "bold"), command=self.open_edit_distribution_window).pack(side="left", padx=4)
        
        ctk.CTkButton(left_btn_frame, text="📁 Archive", fg_color="#6366f1", hover_color="#4f46e5", width=100, height=38, font=("Segoe UI", 11, "bold"), command=self.archive_record).pack(side="left", padx=4)
        ctk.CTkButton(left_btn_frame, text="♻️ Restore", fg_color="#10b981", hover_color="#059669", width=100, height=38, font=("Segoe UI", 11, "bold"), command=self.restore_record).pack(side="left", padx=4)
        
        ctk.CTkButton(left_btn_frame, text="🗑️ Delete Record", fg_color="#ef4444", hover_color="#dc2626", width=130, height=38, font=("Segoe UI", 11, "bold"), command=self.delete_distribution_record).pack(side="left", padx=4)
        
        ctk.CTkButton(btn_frame, text="🔄 Refresh", width=110, height=38, font=("Segoe UI", 11, "bold"), command=self.load_distributions).pack(side="right", padx=4)

        tree_container = ctk.CTkFrame(self.tab_distribution)
        tree_container.pack(side="top", fill="both", expand=True, pady=15, padx=20)
        
        columns = ("dist_id", "student_id", "student_name", "college", "dept", "item_name", "size", "quantity", "distributed_date")
        self.distribution_tree = ttk.Treeview(tree_container, columns=columns, show="headings", height=20)
        
        self.distribution_tree.heading("dist_id", text="ID")
        self.distribution_tree.heading("student_id", text="Student ID")
        self.distribution_tree.heading("student_name", text="👤 Student Name")
        self.distribution_tree.heading("college", text="🏫 College")
        self.distribution_tree.heading("dept", text="📚 Department")
        self.distribution_tree.heading("item_name", text="Item")
        self.distribution_tree.heading("size", text="Size")
        self.distribution_tree.heading("quantity", text="Qty")
        self.distribution_tree.heading("distributed_date", text="Distributed")
        
        self.distribution_tree.column("dist_id", width=40)
        self.distribution_tree.column("student_id", width=90)
        self.distribution_tree.column("student_name", width=140)
        self.distribution_tree.column("college", width=120)
        self.distribution_tree.column("dept", width=120)
        self.distribution_tree.column("item_name", width=130)
        self.distribution_tree.column("size", width=70)
        self.distribution_tree.column("quantity", width=50)
        self.distribution_tree.column("distributed_date", width=120)
        
        dist_scroll = ctk.CTkScrollbar(tree_container, orientation="vertical", command=self.distribution_tree.yview)
        self.distribution_tree.configure(yscroll=dist_scroll.set)
        
        self.distribution_tree.pack(side="left", fill="both", expand=True)
        dist_scroll.pack(side="right", fill="y")
        
        self.load_distributions()

    def on_dist_tab_change(self):
        """Updates the active distribution tab and refreshes."""
        self.current_dist_tab = self.dist_tabs.get()
        self.load_distributions()

    def archive_record(self):
        selected = self.distribution_tree.selection()
        if not selected: return
        dist_id = self.distribution_tree.item(selected[0])['values'][0]
        if self.controller.db.archive_distribution(dist_id):
            self.load_distributions()

    def restore_record(self):
        selected = self.distribution_tree.selection()
        if not selected: return
        dist_id = self.distribution_tree.item(selected[0])['values'][0]
        if self.controller.db.restore_distribution(dist_id):
            self.load_distributions()

    def filter_distributions(self):
        """Filters the distribution table based on search and tab."""
        search_term = self.dist_search_var.get().lower()
        is_archived = getattr(self, 'current_dist_tab', 'History') == 'Archives'
        
        for item in self.distribution_tree.get_children():
            self.distribution_tree.delete(item)
        
        distributions = self.controller.db.fetch_distributions(archived=is_archived)
        
        for dist in distributions:
            student_name = f"{dist['first_name']} {dist['last_name']}"
            item_name = dist['name']
            student_id_num = dist.get('student_num', 'N/A')
            college = dist.get('department', 'N/A')
            dept = dist.get('course', 'N/A')
            
            if search_term in student_name.lower() or search_term in item_name.lower() or search_term in str(student_id_num).lower():
                self.distribution_tree.insert("", tk.END, values=(
                    dist['distribution_id'],
                    student_id_num,
                    student_name,
                    college,
                    dept,
                    item_name,
                    dist.get('size', 'N/A') or 'N/A',
                    dist['quantity_given'],
                    dist['distributed_time']
                ))

    def open_edit_distribution_window(self):
        selected = self.distribution_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a record to edit.")
            return
        
        row_data = self.distribution_tree.item(selected[0])['values']
        dist_id = row_data[0]
        curr_qty = row_data[7]
        curr_size = row_data[6]
        student_name = row_data[2]

        modal = ctk.CTkToplevel(self)
        modal.title(f"Edit Distribution Record #{dist_id}")
        modal.geometry("500x400")
        modal.grab_set()
        modal.attributes('-topmost', True)

        # Header
        header_frame = ctk.CTkFrame(modal, fg_color="#f8f9fa", corner_radius=10)
        header_frame.pack(fill="x", padx=20, pady=(20, 15))
        
        ctk.CTkLabel(header_frame, text=f"Record ID: {dist_id}", font=("Segoe UI", 12, "bold"), 
                    text_color="#3b82f6").pack(padx=15, pady=8)
        ctk.CTkLabel(header_frame, text=f"Student: {student_name}", font=("Segoe UI", 11),
                    text_color="#666").pack(padx=15, pady=(0, 8))
        
        form_frame = ctk.CTkFrame(modal, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        ctk.CTkLabel(form_frame, text="📦 Quantity Given:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))
        qty_frame = ctk.CTkFrame(form_frame, fg_color="#f8f9fa", corner_radius=8)
        qty_frame.pack(fill="x", pady=(0, 20))
        ent_qty = ctk.CTkEntry(qty_frame, height=40, font=("Segoe UI", 12), border_width=0)
        ent_qty.insert(0, str(curr_qty))
        ent_qty.pack(fill="both", padx=12, pady=10)

        ctk.CTkLabel(form_frame, text="👕 Size:", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))
        size_frame = ctk.CTkFrame(form_frame, fg_color="#f8f9fa", corner_radius=8)
        size_frame.pack(fill="x", pady=(0, 20))
        ent_size = ctk.CTkEntry(size_frame, height=40, font=("Segoe UI", 12), border_width=0)
        if curr_size != "N/A":
            ent_size.insert(0, str(curr_size))
        else:
            ent_size.insert(0, "")
        ent_size.pack(fill="both", padx=12, pady=10)

        btn_frame = ctk.CTkFrame(modal, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=(0, 20))

        def save_edit():
            try:
                qty = int(ent_qty.get())
                size = ent_size.get() or None
                if self.controller.db.update_distribution(dist_id, qty, size):
                    messagebox.showinfo("Success", "✓ Record updated successfully!")
                    modal.destroy()
                    self.load_distributions()
                else:
                    messagebox.showerror("Error", "Failed to update record.")
            except ValueError:
                messagebox.showwarning("Warning", "Quantity must be a valid number.")

        ctk.CTkButton(btn_frame, text="💾 Save Changes", command=save_edit, fg_color="#22c55e", 
                     hover_color="#16a34a", font=("Segoe UI", 12, "bold"), height=40).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(btn_frame, text="❌ Cancel", command=modal.destroy, fg_color="#9ca3af",
                     hover_color="#6b7280", font=("Segoe UI", 12, "bold"), height=40).pack(side="left", expand=True, padx=5)

    def delete_distribution_record(self):
        selected = self.distribution_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a record to delete.")
            return
        
        row_data = self.distribution_tree.item(selected[0])['values']
        dist_id = row_data[0]
        student_name = row_data[2]
        item_name = row_data[5]

        response = messagebox.askyesno(
            "🗑️ Delete Distribution Record",
            f"Are you sure you want to delete this record?\n\n"
            f"Record ID: {dist_id}\n"
            f"Student: {student_name}\n"
            f"Item: {item_name}\n\n"
            f"This action cannot be undone."
        )
        
        if response:
            if self.controller.db.delete_distribution(dist_id):
                messagebox.showinfo("Success", "✓ Record deleted successfully!")
                self.load_distributions()
            else:
                messagebox.showerror("Error", "Failed to delete record. Please try again.")

    def load_distributions(self):
        """Loads all distribution records."""
        self.filter_distributions()
    
    def build_accounts_tab(self):
        """Builds the accounts tab with two sub-tabs: Accounts and Student Information"""
        self.accounts_tabview = ctk.CTkTabview(self.tab_accounts)
        self.accounts_tabview.pack(fill="both", expand=True, padx=10, pady=10)
        self.accounts_tabview._segmented_button.configure(font=("Segoe UI", 16, "bold"))
        
        self.tab_accounts_list = self.accounts_tabview.add("   Accounts   ")
        self.tab_student_info = self.accounts_tabview.add("   Student Information   ")
        
        self.build_accounts_list_tab()
        self.build_student_info_tab()

    def build_accounts_list_tab(self):
        """Builds the accounts list view tab"""
        search_frame = ctk.CTkFrame(self.tab_accounts_list, height=60)
        search_frame.pack(fill="x", padx=20, pady=10)
        self.dist_tabs._segmented_button.configure(font=("Segoe UI", 15, "bold"))
        
        ctk.CTkLabel(search_frame, text="Search:", font=("Arial", 12)).pack(side="left", padx=(15, 5))
        self.account_search_var = tk.StringVar()
        self.account_search_var.trace("w", lambda *args: self.filter_accounts())
        search_entry = ctk.CTkEntry(search_frame, textvariable=self.account_search_var, width=250)
        search_entry.pack(side="left", padx=5, pady=10)
        
        ctk.CTkLabel(search_frame, text="Filter by Role:", font=("Arial", 12)).pack(side="left", padx=(15, 5))
        self.role_filter_var = tk.StringVar(value="All")
        role_filter = ctk.CTkComboBox(search_frame, variable=self.role_filter_var, 
                                   values=["All", "admin", "student"], state="readonly", width=150,
                                   command=lambda e: self.filter_accounts())
        role_filter.pack(side="left", padx=5, pady=10)
        
        columns = ("user_id", "username", "email", "phone", "role", "status")
        
        btn_frame = ctk.CTkFrame(self.tab_accounts_list, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=(0, 15), padx=20)
        
        ctk.CTkButton(btn_frame, text="Add Account", fg_color="#22c55e", hover_color="#16a34a", width=120, command=self.open_add_account_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Edit Account", fg_color="#3b82f6", hover_color="#2563eb", width=120, command=self.open_edit_account_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Change Password", fg_color="#8b5cf6", hover_color="#7c3aed", width=140, command=self.open_change_password_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Delete Account", fg_color="#ef4444", hover_color="#dc2626", width=120, command=self.delete_selected_account).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Refresh Table", width=120, command=self.load_accounts).pack(side="right", padx=5)

        tree_container = ctk.CTkFrame(self.tab_accounts_list)
        tree_container.pack(side="top", fill="both", expand=True, pady=10, padx=20)
        
        
        self.accounts_tree = ttk.Treeview(tree_container, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.accounts_tree.heading(col, text=col.replace("_", " ").title())
            if col in ["user_id", "role", "status"]:
                width = 80
            elif col == "username":
                width = 120
            else:
                width = 180
            self.accounts_tree.column(col, width=width)
            
        accounts_scroll = ctk.CTkScrollbar(tree_container, orientation="vertical", command=self.accounts_tree.yview)
        self.accounts_tree.configure(yscroll=accounts_scroll.set)
        
        self.accounts_tree.pack(side="left", fill="both", expand=True)
        accounts_scroll.pack(side="right", fill="y")
        
        btn_frame = ctk.CTkFrame(self.tab_accounts_list, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 15), padx=20)
        
        ctk.CTkButton(btn_frame, text="Add Account", fg_color="#22c55e", hover_color="#16a34a", width=120,
                  command=self.open_add_account_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Edit Account", fg_color="#3b82f6", hover_color="#2563eb", width=120,
                  command=self.open_edit_account_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Change Password", fg_color="#8b5cf6", hover_color="#7c3aed", width=140,
                  command=self.open_change_password_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Delete Account", fg_color="#ef4444", hover_color="#dc2626", width=120,
                  command=self.delete_selected_account).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Refresh Table", width=120,
                  command=self.load_accounts).pack(side="right", padx=5)
        
        self.load_accounts()

    def build_student_info_tab(self):
        """Builds the student information view and edit tab"""
        search_frame = ctk.CTkFrame(self.tab_student_info, height=60)
        search_frame.pack(fill="x", padx=20, pady=10)
        self.dist_tabs._segmented_button.configure(font=("Segoe UI", 15, "bold"))
        
        ctk.CTkLabel(search_frame, text="Search Student:", font=("Arial", 12)).pack(side="left", padx=(15, 5))
        self.student_search_var = tk.StringVar()
        self.student_search_var.trace("w", lambda *args: self.filter_students())
        search_entry = ctk.CTkEntry(search_frame, textvariable=self.student_search_var, width=300)
        search_entry.pack(side="left", padx=5, pady=10)
        
        columns = ("student_id", "first_name", "last_name", "student_num", "gender", "department", "course")
        
        btn_frame = ctk.CTkFrame(self.tab_student_info, fg_color="transparent")
        btn_frame.pack(side="bottom", fill="x", pady=(0, 20), padx=20)
        
        ctk.CTkButton(btn_frame, text="✏️ Edit Student Info", fg_color="#f59e0b", hover_color="#d97706", width=150, height=38, font=("Segoe UI", 11, "bold"), command=self.open_edit_student_window).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔄 Refresh Table", width=120, height=38, font=("Segoe UI", 11, "bold"), command=self.load_student_info).pack(side="right", padx=5)

        tree_container = ctk.CTkFrame(self.tab_student_info)
        tree_container.pack(side="top", fill="both", expand=True, pady=10, padx=20)
        
        self.student_tree = ttk.Treeview(tree_container, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.student_tree.heading(col, text=col.replace("_", " ").title())
            if col == "student_id":
                width = 80
            elif col == "student_num":
                width = 120
            else:
                width = 150
            self.student_tree.column(col, width=width)
            
        student_scroll = ctk.CTkScrollbar(tree_container, orientation="vertical", command=self.student_tree.yview)
        self.student_tree.configure(yscroll=student_scroll.set)
        
        self.student_tree.pack(side="left", fill="both", expand=True)
        student_scroll.pack(side="right", fill="y")
        
        self.load_student_info()

    def filter_accounts(self):
        """Filters the accounts table based on search and role filter."""
        search_term = self.account_search_var.get().lower()
        role_filter = self.role_filter_var.get()
        
        for item in self.accounts_tree.get_children():
            self.accounts_tree.delete(item)
            
        accounts = self.controller.db.fetch_all_users()
        
        for acc in accounts:
            if role_filter != "All" and acc['role'] != role_filter:
                continue
            
            if search_term and not any(search_term in str(acc.get(field, "")).lower() 
                                      for field in ['username', 'email', 'first_name', 'last_name']):
                continue
            
            self.accounts_tree.insert("", tk.END, values=(
                acc['user_id'], acc['username'], acc['email'], acc['phone_number'], acc['role'], 
                acc['status']
            ))

    def load_accounts(self):
        """Loads all user accounts with their verification status."""
        for item in self.accounts_tree.get_children():
            self.accounts_tree.delete(item)
            
        accounts = self.controller.db.fetch_all_users()
        
        for acc in accounts:
            self.accounts_tree.insert("", tk.END, values=(
                acc['user_id'], acc['username'], acc['email'], acc['phone_number'], acc['role'], 
                acc['status']
            ))

    def filter_students(self):
        """Filters the student information table based on search."""
        search_term = self.student_search_var.get().lower()
        
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
            
        accounts = self.controller.db.fetch_all_users()
        
        for acc in accounts:
            if not acc['student_id']:
                continue
            
            if search_term and not any(search_term in str(acc.get(field, "")).lower() 
                                      for field in ['first_name', 'last_name', 'student_num']):
                continue
            
            self.student_tree.insert("", tk.END, values=(
                acc['student_id'], acc['first_name'] or "N/A", acc['last_name'] or "N/A",
                acc['student_num'] or "N/A", acc['gender'] or "N/A",
                acc['department'] or "N/A", acc['course'] or "N/A"
            ))

    def load_student_info(self):
        """Loads all students with their information."""
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
            
        accounts = self.controller.db.fetch_all_users()
        
        for acc in accounts:
            if not acc['student_id']:
                continue
            
            self.student_tree.insert("", tk.END, values=(
                acc['student_id'], acc['first_name'] or "N/A", acc['last_name'] or "N/A",
                acc['student_num'] or "N/A", acc['gender'] or "N/A",
                acc['department'] or "N/A", acc['course'] or "N/A"
            ))

    def open_edit_student_window(self):
        """Opens window to edit student information."""
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student to edit.")
            return
        
        row_data = self.student_tree.item(selected[0])['values']
        student_id, fname, lname, student_num, gender, department, course = row_data
        
        modal = ctk.CTkToplevel(self)
        modal.title(f"Edit Student - {fname} {lname}")
        modal.geometry("550x650")
        modal.grab_set()
        modal.attributes('-topmost', True)
        
        ctk.CTkLabel(modal, text="Edit Student Information", font=("Arial", 18, "bold")).pack(pady=(20, 10))
        
        def create_entry(parent, label_text, default_val=""):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.pack(fill="x", padx=40, pady=5)
            ctk.CTkLabel(frame, text=label_text, width=140, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(frame)
            if default_val and default_val != "N/A":
                entry.insert(0, str(default_val))
            entry.pack(side="left", fill="x", expand=True)
            return entry
        
        ent_fname = create_entry(modal, "First Name:", fname)
        ent_lname = create_entry(modal, "Last Name:", lname)
        ent_snum = create_entry(modal, "Student Number:", student_num)
        
        frame_gender = ctk.CTkFrame(modal, fg_color="transparent")
        frame_gender.pack(fill="x", padx=40, pady=5)
        ctk.CTkLabel(frame_gender, text="Gender:", width=140, anchor="w").pack(side="left")
        combo_gender = ctk.CTkComboBox(frame_gender, values=["Male", "Female", "Other"], state="readonly")
        if gender and gender != "N/A":
            combo_gender.set(gender)
        combo_gender.pack(side="left", fill="x", expand=True)
        
        frame_dept = ctk.CTkFrame(modal, fg_color="transparent")
        frame_dept.pack(fill="x", padx=40, pady=5)
        ctk.CTkLabel(frame_dept, text="Department:", width=140, anchor="w").pack(side="left")
        combo_dept = ctk.CTkComboBox(frame_dept, values=get_departments(), state="readonly")
        if department and department != "N/A":
            combo_dept.set(department)
        combo_dept.pack(side="left", fill="x", expand=True)
        
        frame_course = ctk.CTkFrame(modal, fg_color="transparent")
        frame_course.pack(fill="x", padx=40, pady=5)
        ctk.CTkLabel(frame_course, text="Course:", width=140, anchor="w").pack(side="left")
        combo_course = ctk.CTkComboBox(frame_course, state="readonly", values=[])
        if department and department != "N/A":
            combo_course.configure(values=get_courses_by_department(department))
            if course and course != "N/A":
                combo_course.set(course)
        combo_course.pack(side="left", fill="x", expand=True)
        
        def update_courses_on_dept_change(dept):
            """Update course dropdown when department changes."""
            if dept:
                courses = get_courses_by_department(dept)
                combo_course.configure(values=courses)
                combo_course.set("")
            else:
                combo_course.configure(values=[])
                combo_course.set("")
        
        combo_dept.configure(command=update_courses_on_dept_change)
        
        def save_student_changes():
            """Save student information changes."""
            student_data = {
                'first_name': ent_fname.get(),
                'last_name': ent_lname.get(),
                'student_num': ent_snum.get(),
                'gender': combo_gender.get(),
                'department': combo_dept.get(),
                'course': combo_course.get()
            }
            
            if self.controller.db.update_student_info(
                student_id,
                first_name=student_data['first_name'],
                last_name=student_data['last_name'],
                student_num=student_data['student_num'],
                gender=student_data['gender'],
                department=student_data['department'],
                course=student_data['course']
            ):
                messagebox.showinfo("Success", "Student information updated!")
                modal.destroy()
                self.load_student_info()
            else:
                messagebox.showerror("Error", "Failed to update student information.")
        
        ctk.CTkButton(modal, text="Save Changes", fg_color="#22c55e", hover_color="#16a34a", 
                      font=("Arial", 14, "bold"), height=45, command=save_student_changes).pack(pady=40, padx=40, fill="x")

    def open_edit_account_window(self):
        """Opens edit window for user account and status verification."""
        selected = self.accounts_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an account to edit.")
            return
        
        row_data = self.accounts_tree.item(selected[0])['values']
        user_id, username, email, phone, role, status = row_data
        
        modal = ctk.CTkToplevel(self)
        modal.title(f"Edit Account - {username}")
        modal.geometry("500x450")
        modal.grab_set()
        modal.attributes('-topmost', True)
        
        ctk.CTkLabel(modal, text="Edit Account Information", font=("Arial", 18, "bold")).pack(pady=(20, 10))
        
        def create_entry(parent, label_text, default_val=""):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.pack(fill="x", padx=40, pady=5)
            ctk.CTkLabel(frame, text=label_text, width=120, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(frame)
            if default_val and default_val != "N/A":
                entry.insert(0, str(default_val))
            entry.pack(side="left", fill="x", expand=True)
            return entry
        
        ctk.CTkLabel(modal, text="User Information", font=("Arial", 14, "bold"), text_color="#3b82f6").pack(anchor="w", padx=40, pady=(15, 5))
        ent_email = create_entry(modal, "Email:", email)
        ent_phone = create_entry(modal, "Phone:", phone)

        frame_status = ctk.CTkFrame(modal, fg_color="transparent")
        frame_status.pack(fill="x", padx=40, pady=5)
        ctk.CTkLabel(frame_status, text="Status:", width=120, anchor="w").pack(side="left")
        combo_status = ctk.CTkComboBox(frame_status, values=["pending", "verified", "disabled"], state="readonly")
        combo_status.set(status)
        combo_status.pack(side="left", fill="x", expand=True)
        
        def save_changes():
            """Save all changes."""
            try:
                self.controller.db.update_user_info(user_id, ent_email.get(), ent_phone.get())
                
                self.controller.db.update_user_status(user_id, combo_status.get())
                
                messagebox.showinfo("Success", "Account information updated!")
                modal.destroy()
                self.load_accounts() 
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save changes: {str(e)}")
        
        ctk.CTkButton(modal, text="Save Changes", fg_color="#22c55e", hover_color="#16a34a", 
                      font=("Arial", 14, "bold"), height=45, command=save_changes).pack(pady=40, padx=40, fill="x")

    def open_add_account_window(self):
        """Creates a pop-up modal to add a new user account."""
        modal = ctk.CTkToplevel(self)
        modal.title("Add New Account")
        modal.geometry("600x400")
        modal.grab_set()
        modal.attributes('-topmost', True)
        
        # Changed CTkScrollableFrame to a standard CTkFrame
        main_frame = ctk.CTkFrame(modal, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(main_frame, text="New User Account", font=("Arial", 20, "bold")).pack(pady=(10, 20))
        
        def create_entry(parent, label_text):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.pack(fill="x", padx=30, pady=5)
            ctk.CTkLabel(frame, text=label_text, width=140, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(frame)
            entry.pack(side="left", fill="x", expand=True)
            return entry
        
        ent_username = create_entry(main_frame, "Username:")
        ent_password = create_entry(main_frame, "Password:")
        ent_email = create_entry(main_frame, "Email:")
        ent_phone = create_entry(main_frame, "Phone:")
        
        frame_role = ctk.CTkFrame(main_frame, fg_color="transparent")
        frame_role.pack(fill="x", padx=30, pady=5)
        ctk.CTkLabel(frame_role, text="Role:", width=140, anchor="w").pack(side="left")
        role_var = tk.StringVar(value="admin")
        combo_role = ctk.CTkComboBox(frame_role, variable=role_var, values=["admin", "student"], state="readonly")
        combo_role.pack(side="left", fill="x", expand=True)
        
        student_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        
        ctk.CTkLabel(student_frame, text="Student Information", font=("Arial", 16, "bold"), text_color="#3b82f6").pack(pady=(20, 10))
        ent_fname = create_entry(student_frame, "First Name:")
        ent_lname = create_entry(student_frame, "Last Name:")
        ent_snum = create_entry(student_frame, "Student Number:")
        
        frame_gender = ctk.CTkFrame(student_frame, fg_color="transparent")
        frame_gender.pack(fill="x", padx=30, pady=5)
        ctk.CTkLabel(frame_gender, text="Gender:", width=140, anchor="w").pack(side="left")
        combo_gender = ctk.CTkComboBox(frame_gender, values=["Male", "Female", "Other"], state="readonly")
        combo_gender.pack(side="left", fill="x", expand=True)
        
        frame_dept = ctk.CTkFrame(student_frame, fg_color="transparent")
        frame_dept.pack(fill="x", padx=30, pady=5)
        ctk.CTkLabel(frame_dept, text="Department:", width=140, anchor="w").pack(side="left")
        combo_dept = ctk.CTkComboBox(frame_dept, values=get_departments(), state="readonly")
        combo_dept.pack(side="left", fill="x", expand=True)
        
        frame_course = ctk.CTkFrame(student_frame, fg_color="transparent")
        frame_course.pack(fill="x", padx=30, pady=5)
        ctk.CTkLabel(frame_course, text="Course:", width=140, anchor="w").pack(side="left")
        combo_course = ctk.CTkComboBox(frame_course, state="readonly", values=[])
        combo_course.pack(side="left", fill="x", expand=True)
        
        def update_courses_on_dept_change(dept):
            """Update course dropdown when department changes."""
            if dept:
                courses = get_courses_by_department(dept)
                combo_course.configure(values=courses)
                combo_course.set("")
            else:
                combo_course.configure(values=[])
                combo_course.set("")
        
        combo_dept.configure(command=update_courses_on_dept_change)
        
        def toggle_student_form(*args):
            """Show/hide student fields based on role selection."""
            if role_var.get() == "student":
                student_frame.pack(fill="both", expand=True)
            else:
                student_frame.pack_forget()
        
        role_var.trace("w", toggle_student_form)
        
        def save_account():
            """Save new account to database."""
            if not all([ent_username.get(), ent_password.get(), ent_email.get(), ent_phone.get()]):
                messagebox.showwarning("Warning", "Please fill in all required fields.")
                return
            
            user_id = self.controller.db.create_user(
                ent_username.get(), ent_email.get(), ent_password.get(), 
                ent_phone.get(), role_var.get()
            )
            
            if not user_id:
                messagebox.showerror("Error", "Failed to create user account.")
                return
            
            if role_var.get() == "student":
                if not all([ent_fname.get(), ent_lname.get(), ent_snum.get(), combo_gender.get(), combo_dept.get(), combo_course.get()]):
                    messagebox.showwarning("Warning", "Please fill in all student fields.")
                    return
                
                if not self.controller.db.create_student(
                    user_id, ent_fname.get(), ent_lname.get(), 
                    ent_snum.get(), combo_gender.get(), combo_course.get(), combo_dept.get()
                ):
                    messagebox.showerror("Error", "Failed to create student record.")
                    return
            
            messagebox.showinfo("Success", "Account created successfully!")
            modal.destroy()
            self.load_accounts()
            self.load_student_info()
        
        ctk.CTkButton(main_frame, text="Create Account", fg_color="#22c55e", hover_color="#16a34a", 
                      font=("Arial", 14, "bold"), height=45, command=save_account).pack(pady=40, padx=30, fill="x")

    def open_change_password_window(self):
        """Opens window to change a user's password."""
        selected = self.accounts_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an account.")
            return
        
        row_data = self.accounts_tree.item(selected[0])['values']
        user_id = row_data[0]
        username = row_data[1]
        
        modal = ctk.CTkToplevel(self)
        modal.title(f"Change Password - {username}")
        modal.geometry("450x300")
        modal.grab_set()
        modal.attributes('-topmost', True)
        
        container = ctk.CTkFrame(modal, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=40, pady=30)

        ctk.CTkLabel(container, text="Change Password", font=("Arial", 18, "bold")).pack(pady=(0, 20))
        ctk.CTkLabel(container, text=f"New Password for {username}:", font=("Arial", 12)).pack(anchor="w", pady=(5, 0))
        
        ent_password = ctk.CTkEntry(container, show="*", height=40)
        ent_password.pack(fill="x", pady=10)
        
        def save_password():
            new_password = ent_password.get()
            if not new_password:
                messagebox.showwarning("Warning", "Password cannot be empty.")
                return
            
            if self.controller.db.change_user_password(user_id, new_password):
                messagebox.showinfo("Success", "Password updated successfully!")
                modal.destroy()
            else:
                messagebox.showerror("Error", "Failed to update password.")
        
        ctk.CTkButton(container, text="Save Password", fg_color="#3b82f6", hover_color="#2563eb", 
                      font=("Arial", 14, "bold"), height=45, command=save_password).pack(fill="x", pady=(10, 0))

    def delete_selected_account(self):
        """Deletes the selected user account."""
        selected = self.accounts_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an account to delete.")
            return
        
        row_data = self.accounts_tree.item(selected[0])['values']
        user_id = row_data[0]
        username = row_data[1]
        
        if user_id == self.controller.current_user['user_id']:
            messagebox.showerror("Error", "You cannot delete your own account while logged in.")
            return
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete account '{username}'?"):
            if self.controller.db.delete_account(user_id):
                messagebox.showinfo("Success", "Account deleted successfully!")
                self.load_accounts()
            else:
                messagebox.showerror("Error", "Failed to delete account.")