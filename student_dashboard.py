import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import webbrowser
import customtkinter as ctk
from PIL import Image, ImageTk, ImageOps 
from datetime import datetime
import io
import os

class StudentDashboard(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.student_data = None
        self.selected_photo = None
        self.is_initialized = False
        self.loading_overlay = ctk.CTkFrame(self, fg_color="#f8fafc")
        loading_card = ctk.CTkFrame(self.loading_overlay, fg_color="white", corner_radius=15, 
                                    border_width=1, border_color="#e5e7eb")
        loading_card.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(loading_card, text="⏳", font=("Segoe UI", 48)).pack(pady=(25, 10))
        
        self.loading_label = ctk.CTkLabel(loading_card, text="Preparing dashboard...", 
                                     font=("Segoe UI", 16, "bold"), text_color="#1e40af")
        self.loading_label.pack(padx=50, pady=(0, 15))
    
        self.loading_progress = ctk.CTkProgressBar(loading_card, width=250, height=8, 
                                                   progress_color="#3b82f6", fg_color="#e5e7eb")
        self.loading_progress.pack(pady=(0, 30), padx=40)
        self.loading_progress.set(0)
        self.header_frame = ctk.CTkFrame(self, height=70, corner_radius=0, fg_color="#1e40af")
        self.header_frame.pack(fill="x", side="top")
        
        header_content = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=25, pady=12)
        
        self.welcome_label = ctk.CTkLabel(header_content, text="📚 Student Dashboard", 
                                         font=("Segoe UI", 26, "bold"), text_color="white")
        self.welcome_label.pack(side="left", anchor="w")
        
        self.btn_logout = ctk.CTkButton(header_content, text="🚪 Logout", width=120, height=40,
                                        fg_color="#ef4444", hover_color="#dc2626",
                                        font=("Segoe UI", 11, "bold"),
                                        command=self.controller.logout_user)
        self.btn_logout.pack(side="right", padx=10)

        self.btn_faq = ctk.CTkButton(header_content, text="❔ FAQ", width=80, height=40,
                                     fg_color="#3b82f6", hover_color="#2563eb",
                                     font=("Segoe UI", 12, "bold"),
                                     command=self.show_faq_modal)
        self.btn_faq.pack(side="right", padx=10)
        
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=10)

        self.tabview._segmented_button.configure(font=("Segoe UI", 18, "bold"))
        
        self.tab_home = self.tabview.add("📊 Dashboard")
        self.tab_supplies = self.tabview.add("📦 Supplies")
        self.tab_history = self.tabview.add("📜 History")
        self.tab_profile = self.tabview.add("👤 Profile")
    
        self.setup_treeview_style()
        self.build_dashboard_tab()
        self.build_supplies_tab()
        self.build_history_tab()
        self.build_profile_tab()

    def auto_refresh(self):
        if self.is_initialized and self.student_data:
            self.refresh_dashboard()
            self.refresh_history()
        self.after(30000, self.auto_refresh)    

    def setup_treeview_style(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", 
                        background="#ffffff",
                        foreground="#1f2937",
                        rowheight=40,
                        fieldbackground="#ffffff",
                        bordercolor="#e5e7eb",
                        borderwidth=1,
                        font=("Segoe UI", 11),
                        padding=8)
        style.map("Treeview", 
                  background=[('selected', '#3b82f6')],
                  foreground=[('selected', 'white')])
        style.configure("Treeview.Heading", 
                        background="#f3f4f6", 
                        foreground="#1f2937", 
                        relief="flat",
                        font=("Segoe UI", 12, "bold"),
                        padding=10,
                        borderwidth=1,
                        bordercolor="#d1d5db") 
        style.map("Treeview.Heading", background=[('active', '#e5e7eb')], relief=[('pressed', 'sunken')])

    
    def initialize_if_needed(self):
        """Called when frame is shown to initialize student data."""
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
            
            self.loading_label.configure(text="Fetching student profile...")
            self.loading_progress.set(0.3)
            self.update_idletasks()
            self.load_student_data()
            
            self.loading_label.configure(text="Loading notifications...")
            self.loading_progress.set(0.5)
            self.update_idletasks()
            self.update_header()
            self.refresh_dashboard()
            
            self.loading_label.configure(text="Loading available supplies...")
            self.loading_progress.set(0.8)
            self.update_idletasks()
            self.refresh_supplies()
            
            self.loading_label.configure(text="Finalizing dashboard...")
            self.loading_progress.set(1.0)
            self.update_idletasks()
            self.refresh_history()
            self.refresh_profile()
            
            self.is_initialized = True
            
            self.after(300, self.loading_overlay.place_forget)
            
        except Exception as e:
            print(f"Initialization Error: {e}")
            messagebox.showerror("Initialization Error", f"Failed to load dashboard data: {e}")
            self.loading_overlay.place_forget()
    
    def on_tab_changed(self, event):
        """Called when a tab is switched to. Initialize student data if needed."""
        if not self.is_initialized:
            self.initialize_if_needed()
    
    def update_header(self):
        """Update the welcome message with student name."""
        if self.student_data:
            welcome_text = f"Welcome, {self.student_data['first_name']} {self.student_data['last_name']}"
            self.welcome_label.configure(text=welcome_text)
        else:
            self.welcome_label.configure(text="Student Dashboard")
    
    def load_student_data(self):
        """Load student data from database."""
        if not self.controller.current_user:
            return None
        
        if not self.controller.current_user.get('user_id'):
            return None
        
        try:
            user_id = self.controller.current_user['user_id']
            self.student_data = self.controller.db.fetch_student_by_user_id(user_id)
            if self.student_data:
                return self.student_data
        except Exception as e:
            print(f"Error loading student data: {e}")
        
        return None
    
    def build_dashboard_tab(self):
        """Build dashboard with summary cards, notifications, and supply requests."""
        self.tab_home.grid_columnconfigure(0, weight=1)
        self.tab_home.grid_rowconfigure(1, weight=1)

        summary_frame = ctk.CTkFrame(self.tab_home, fg_color="transparent")
        summary_frame.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="ew")
        summary_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.card_notif = ctk.CTkFrame(summary_frame, fg_color="#3b82f6", corner_radius=12)
        self.card_notif.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        self.lbl_notif_count = ctk.CTkLabel(self.card_notif, text="0", font=("Segoe UI", 36, "bold"), text_color="white")
        self.lbl_notif_count.pack(pady=(15, 0))
        ctk.CTkLabel(self.card_notif, text="Unread Notifications", font=("Segoe UI", 13, "bold"), text_color="#e0e7ff").pack(pady=(0, 15))

        self.card_req = ctk.CTkFrame(summary_frame, fg_color="#f59e0b", corner_radius=12)
        self.card_req.grid(row=0, column=1, padx=10, sticky="nsew")
        self.lbl_req_count = ctk.CTkLabel(self.card_req, text="0", font=("Segoe UI", 36, "bold"), text_color="white")
        self.lbl_req_count.pack(pady=(15, 0))
        ctk.CTkLabel(self.card_req, text="Active Requests", font=("Segoe UI", 13, "bold"), text_color="#fef3c7").pack(pady=(0, 15))

        self.card_dist = ctk.CTkFrame(summary_frame, fg_color="#10b981", corner_radius=12)
        self.card_dist.grid(row=0, column=2, padx=(10, 0), sticky="nsew")
        self.lbl_dist_count = ctk.CTkLabel(self.card_dist, text="0", font=("Segoe UI", 36, "bold"), text_color="white")
        self.lbl_dist_count.pack(pady=(15, 0))
        ctk.CTkLabel(self.card_dist, text="Items Received", font=("Segoe UI", 13, "bold"), text_color="#d1fae5").pack(pady=(0, 15))

        content_frame = ctk.CTkFrame(self.tab_home, fg_color="transparent")
        content_frame.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure((0, 1), weight=1)

        notif_frame = ctk.CTkFrame(content_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        notif_frame.grid(row=0, column=0, pady=(0, 10), sticky="nsew")
        
        notif_header = ctk.CTkFrame(notif_frame, fg_color="transparent")
        notif_header.pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(notif_header, text="🔔 Notifications", font=("Segoe UI", 16, "bold"), text_color="#1e40af").pack(side="left")
        ctk.CTkButton(notif_header, text="🔄 Refresh", width=75, height=28, font=("Segoe UI", 11, "bold"), command=self.refresh_dashboard).pack(side="right")
        
        self.notif_feed = ctk.CTkScrollableFrame(notif_frame, fg_color="transparent")
        self.notif_feed.pack(fill="both", expand=True, padx=30, pady=(0, 15))

        req_frame = ctk.CTkFrame(content_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        req_frame.grid(row=1, column=0, pady=(10, 0), sticky="nsew")
        
        req_header = ctk.CTkFrame(req_frame, fg_color="transparent")
        req_header.pack(fill="x", padx=15, pady=(15, 10))
        ctk.CTkLabel(req_header, text="📋 My Requests", font=("Segoe UI", 16, "bold"), text_color="#1e40af").pack(side="left")
        
        self.req_status_filter = tk.StringVar(value="All")
        ctk.CTkComboBox(req_header, variable=self.req_status_filter, values=["All", "Pending", "Approved", "Waiting Stock", "Completed"], state="readonly", width=120, height=28, command=lambda e: self.refresh_dashboard()).pack(side="right")
        
        req_columns = ("Item", "Qty", "Status", "Date")
        self.req_tree = ttk.Treeview(req_frame, columns=req_columns, show="headings")
        self.req_tree.heading("Item", text="Item")
        self.req_tree.heading("Qty", text="Qty")
        self.req_tree.heading("Status", text="Status")
        self.req_tree.heading("Date", text="Date")
        self.req_tree.column("Item", width=300, stretch=True)
        self.req_tree.column("Qty", width=100)
        self.req_tree.column("Status", width=150)
        self.req_tree.column("Date", width=150, anchor="e")
        
        r_scroll = ctk.CTkScrollbar(req_frame, orientation="vertical", command=self.req_tree.yview)
        self.req_tree.configure(yscroll=r_scroll.set)
        self.req_tree.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=(0, 15))
        r_scroll.pack(side="right", fill="y", padx=(0, 15), pady=(0, 15))
        
        self.refresh_dashboard()

    def refresh_dashboard(self):
        """Refresh notifications feed, supply requests table, and top summary cards."""
        for item in self.req_tree.get_children(): 
            self.req_tree.delete(item)
            
        for widget in self.notif_feed.winfo_children(): 
            widget.destroy()
        
        if not getattr(self, 'student_data', None): return
        
        notifications = self.controller.db.fetch_notifications(self.controller.current_user['user_id']) or []
        requests = self.controller.db.fetch_supply_requests(self.student_data['student_id']) or []
        try: 
            distributions = self.controller.db.fetch_distributions(self.student_data['student_id']) or []
        except: 
            distributions = []

        unread = 0
        for n in notifications:
            val = n.get('is_read')
            if isinstance(val, bytes): val = int.from_bytes(val, 'little')
            if not val or val == '0': unread += 1
            
        active_req = sum(1 for r in requests if str(r.get('status', '')).lower() in ['pending', 'waiting stock', 'approved'])
        dist_count = len(distributions)

        if hasattr(self, 'lbl_notif_count'):
            self.lbl_notif_count.configure(text=str(unread))
            self.lbl_req_count.configure(text=str(active_req))
            self.lbl_dist_count.configure(text=str(dist_count))

        def safe_format_date(date_val, include_time=True):
            if not date_val: return "No Date"
            try:
                from datetime import datetime
                if hasattr(date_val, 'strftime'): return date_val.strftime("%b %d, %I:%M %p") if include_time else date_val.strftime("%b %d, %Y")
                d_str = str(date_val).split('.')[0]
                dt = datetime.strptime(d_str, "%Y-%m-%d %H:%M:%S")
                return dt.strftime("%b %d, %I:%M %p") if include_time else dt.strftime("%b %d, %Y")
            except Exception: return str(date_val)[:16]

        for notif in sorted(notifications, key=lambda x: str(x.get('created_time', '')), reverse=True):
            val = notif.get('is_read')
            if isinstance(val, bytes): val = int.from_bytes(val, 'little')
            is_read = bool(val and val != '0')
            
            bg_color = "#f8fafc" if is_read else "#eff6ff"
            border = "#e5e7eb" if is_read else "#bfdbfe"
            
            card = ctk.CTkFrame(self.notif_feed, fg_color=bg_color, border_width=1, border_color=border, corner_radius=8)
            card.pack(fill="x", pady=4, padx=5)
            
            header = ctk.CTkFrame(card, fg_color="transparent")
            header.pack(fill="x", padx=10, pady=(8, 2))
            
            status_dot = "💬" if is_read else "🔵"
            ctk.CTkLabel(header, text=f"{status_dot} {safe_format_date(notif.get('created_time'))}", font=("Segoe UI", 11, "bold"), text_color="#1e40af" if not is_read else "#6b7280").pack(side="left")
            
            btn_frame = ctk.CTkFrame(header, fg_color="transparent")
            btn_frame.pack(side="right")
            
            if not is_read:
                ctk.CTkButton(btn_frame, text="✓ Mark Read", width=60, height=22, font=("Segoe UI", 10, "bold"), fg_color="#3b82f6", hover_color="#2563eb", 
                              command=lambda n_id=notif['notif_id']: [self.controller.db.mark_notification_read(n_id), self.refresh_dashboard()]).pack(side="left", padx=2)
            ctk.CTkButton(btn_frame, text="🗑️", width=30, height=22, font=("Segoe UI", 10), fg_color="#ef4444", hover_color="#dc2626",
                          command=lambda n_id=notif['notif_id']: [self.controller.db.delete_notification(n_id), self.refresh_dashboard()]).pack(side="left", padx=2)

            ctk.CTkLabel(card, text=notif['message'], font=("Segoe UI", 12), text_color="#374151", justify="left", wraplength=700).pack(fill="x", anchor="w", padx=15, pady=(5, 12))

        filter_req = getattr(self, 'req_status_filter', tk.StringVar(value="All")).get()
        for req in sorted(requests, key=lambda x: str(x.get('requested_date', '')), reverse=True):
            size_display = req.get('size_requested') or ''
            qty_text = f"{req['quantity_requested']} {size_display}".strip()
            
            if filter_req == "All" or req['status'] == filter_req:
                req_date_str = safe_format_date(req.get('requested_date'), include_time=False)
                self.req_tree.insert("", tk.END, values=(req['name'], qty_text, req['status'], req_date_str))

    def build_supplies_tab(self):
        """Build supplies tab with inventory gallery, filtering, and search."""
        # Header
        header_frame = ctk.CTkFrame(self.tab_supplies, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 15))
        
        ctk.CTkLabel(header_frame, text="📦 Supplies", 
                     font=("Segoe UI", 22, "bold"), text_color="#1e40af").pack(anchor="w")
        ctk.CTkLabel(header_frame, text="Browse and request items from our inventory", 
                     font=("Segoe UI", 12), text_color="#6b7280").pack(anchor="w", pady=(2, 0))
        
        filter_frame = ctk.CTkFrame(self.tab_supplies, fg_color="#f8f9fa", corner_radius=10)
        filter_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        filter_inner = ctk.CTkFrame(filter_frame, fg_color="transparent")
        filter_inner.pack(fill="both", padx=15, pady=12)
        
        ctk.CTkLabel(filter_inner, text="🔍 Search:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 8))
        self.supply_search_var = tk.StringVar()
        self.supply_search_var.trace("w", lambda *args: self.refresh_supplies())
        ctk.CTkEntry(filter_inner, textvariable=self.supply_search_var, placeholder_text="Search items...", 
                    width=200, height=35).pack(side="left", padx=5)

        ctk.CTkLabel(filter_inner, text="📂 Category:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(15, 8))
        self.category_filter = ctk.CTkComboBox(filter_inner, state="readonly", width=200, height=35,
                                              command=lambda e: self.refresh_supplies())
        self.category_filter.pack(side="left", padx=5)
        
        btn_refresh = ctk.CTkButton(filter_inner, text="🔄 Refresh", width=100, height=35, 
                                   font=("Segoe UI", 11, "bold"), command=self.refresh_supplies)
        btn_refresh.pack(side="right", padx=(15, 0))
        
        self.gallery_frame = ctk.CTkScrollableFrame(self.tab_supplies, fg_color="transparent")
        self.gallery_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        self.gallery_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        self.refresh_supplies()
    
    def build_history_tab(self):
        """Build history tab with distribution records, search, and filtering."""
        header_frame = ctk.CTkFrame(self.tab_history, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 15))
        ctk.CTkLabel(header_frame, text="📜 History", font=("Segoe UI", 22, "bold"), text_color="#1e40af").pack(anchor="w")

        search_frame = ctk.CTkFrame(self.tab_history, fg_color="#f8f9fa", corner_radius=10)
        search_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        search_inner = ctk.CTkFrame(search_frame, fg_color="transparent")
        search_inner.pack(fill="both", padx=15, pady=12)
        ctk.CTkLabel(search_inner, text="🔍 Search:", font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 8))
        self.history_search_var = tk.StringVar()
        self.history_search_var.trace("w", lambda *args: self.refresh_history())
        ctk.CTkEntry(search_inner, textvariable=self.history_search_var, placeholder_text="Item name...", width=200, height=35).pack(side="left", padx=5)

        tree_frame = ctk.CTkFrame(self.tab_history, fg_color="white", corner_radius=10, border_width=1, border_color="#e5e7eb")
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = ("dist_id", "item_name", "category", "quantity", "mop", "amount", "received_date")
        self.history_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        
        self.history_tree.heading("dist_id", text="ID")
        self.history_tree.heading("item_name", text="📦 Item Name")
        self.history_tree.heading("category", text="📂 Category")
        self.history_tree.heading("quantity", text="Qty (Size)")
        self.history_tree.heading("mop", text="Payment Mode")
        self.history_tree.heading("amount", text="Amount")
        self.history_tree.heading("received_date", text="📅 Received")
        
        self.history_tree.column("dist_id", width=50, anchor="center")
        self.history_tree.column("item_name", width=200)
        self.history_tree.column("category", width=120)
        self.history_tree.column("quantity", width=100, anchor="center")
        self.history_tree.column("mop", width=120, anchor="center")
        self.history_tree.column("amount", width=100, anchor="center")
        self.history_tree.column("received_date", width=150, anchor="center")
        
        history_scroll = ctk.CTkScrollbar(tree_frame, orientation="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscroll=history_scroll.set)
        self.history_tree.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        history_scroll.pack(side="right", fill="y", padx=0, pady=15)
        
        self.refresh_history()

    def refresh_history(self):
        for item in self.history_tree.get_children(): self.history_tree.delete(item)
        if not self.student_data: return
            
        search_term = self.history_search_var.get().lower()
        distributions = self.controller.db.fetch_distributions(self.student_data['student_id'])
        distributions.sort(key=lambda x: x['distributed_time'], reverse=True)

        for dist in distributions:
            item_name = dist['name']
            category = dist['category']
            size_val = dist.get('size')
            quantity_display = f"{dist['quantity_given']}"
            if size_val and size_val != 'N/A':
                quantity_display += f" ({size_val})"
            
            if search_term in item_name.lower() or search_term in category.lower():
                self.history_tree.insert("", tk.END, values=(
                    dist['distribution_id'],
                    item_name,
                    category,
                    quantity_display,
                    dist.get('mop', 'N/A') or 'N/A',
                    f"₱{dist.get('payment_amount', '0.00')}",
                    dist['distributed_time']
                ))  
    
    def build_profile_tab(self):
        """Build profile tab with account and student info, plus password change."""
        self.profile_container = ctk.CTkFrame(self.tab_profile, fg_color="transparent")
        self.profile_container.pack(fill="both", expand=True, padx=20, pady=20)

        self.profile_loading_label = ctk.CTkLabel(self.profile_container, text="📂 Loading profile...", 
                                                 font=("Segoe UI", 14), text_color="#6b7280")
        self.profile_loading_label.pack(pady=50)

    def refresh_profile(self):
        """Refresh profile tab content."""
        for widget in self.profile_container.winfo_children():
            widget.destroy()

        if not self.student_data:
            # Try to load again if missing
            self.load_student_data()
            
        if not self.student_data:
            ctk.CTkLabel(self.profile_container, text="📂 Student profile data not found.\nPlease contact admin if this persists.", 
                     font=("Segoe UI", 14), pady=50, text_color="#ef4444").pack()
            return
        
        scroll_frame = ctk.CTkScrollableFrame(self.profile_container, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        header_section = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        header_section.pack(fill="x", padx=20, pady=(20, 15))
        ctk.CTkLabel(header_section, text="👤 My Profile", font=("Segoe UI", 24, "bold"), text_color="#1e40af").pack(anchor="w")
        
        sections_container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        sections_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        acct_frame = ctk.CTkFrame(sections_container, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        acct_frame.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=15)
        
        ctk.CTkLabel(acct_frame, text="🔐 Account Information", font=("Segoe UI", 16, "bold"), text_color="#1e40af").pack(anchor="w", padx=20, pady=(15, 10))
        
        user_data = self.controller.current_user or {}
        user_id = user_data.get('user_id', 'N/A')
        username = user_data.get('username', 'N/A')
        email = user_data.get('email', 'N/A')
        role = user_data.get('role', 'N/A').capitalize()
        status = user_data.get('status', 'N/A').capitalize()
        
        info_grid = ctk.CTkFrame(acct_frame, fg_color="transparent")
        info_grid.pack(fill="x", padx=20, pady=(0, 20))
        
        fields = [
            ("User ID", user_id),
            ("Username", username),
            ("Email", email),
            ("Role", role),
            ("Status", status)
        ]
        
        for i, (label, value) in enumerate(fields):
            ctk.CTkLabel(info_grid, text=label, font=("Segoe UI", 11, "bold"), text_color="#6b7280").grid(row=i, column=0, sticky="w", pady=8)
            ctk.CTkLabel(info_grid, text=value, font=("Segoe UI", 12), text_color="#1f2937").grid(row=i, column=1, sticky="w", padx=15, pady=8)
        
        student_frame = ctk.CTkFrame(sections_container, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        student_frame.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=15)
        
        ctk.CTkLabel(student_frame, text="🎓 Student Information", font=("Segoe UI", 16, "bold"), text_color="#1e40af").pack(anchor="w", padx=20, pady=(15, 10))
        
        s_fields = [
            ("First Name", self.student_data['first_name']),
            ("Last Name", self.student_data['last_name']),
            ("Student Number", self.student_data['student_num']),
            ("Gender", self.student_data['gender']),
            ("Course", self.student_data.get('course', 'N/A')),
            ("Department", self.student_data.get('department', 'N/A'))
        ]
        
        s_info_grid = ctk.CTkFrame(student_frame, fg_color="transparent")
        s_info_grid.pack(fill="x", padx=20, pady=(0, 20))
        
        for i, (label, value) in enumerate(s_fields):
            ctk.CTkLabel(s_info_grid, text=label, font=("Segoe UI", 11, "bold"), text_color="#6b7280").grid(row=i, column=0, sticky="w", pady=8)
            ctk.CTkLabel(s_info_grid, text=value, font=("Segoe UI", 12), text_color="#1f2937").grid(row=i, column=1, sticky="w", padx=15, pady=8)
        
        # Security Section
        pwd_frame = ctk.CTkFrame(scroll_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        pwd_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkLabel(pwd_frame, text="🔒 Security", font=("Segoe UI", 16, "bold"), text_color="#1e40af").pack(anchor="w", padx=20, pady=(15, 10))
        
        ctk.CTkButton(pwd_frame, text="🔑 Change Password", width=200, height=45, font=("Segoe UI", 12, "bold"),
                      fg_color="#8b5cf6", hover_color="#7c3aed",
                  command=self.open_change_password_window).pack(anchor="w", padx=20, pady=(0, 20))
    
    def refresh_supplies(self):
        """Refresh inventory gallery with search and category filtering."""
        # Clear existing items
        for widget in self.gallery_frame.winfo_children():
            widget.destroy()
        
        all_items = self.controller.db.fetch_supplies()
        
        if not all_items:
            ctk.CTkLabel(self.gallery_frame, text="No items available in database", font=("Arial", 14)).pack(pady=40)
            return
        
        search_term = self.supply_search_var.get().lower()
        selected_category = self.category_filter.get() if self.category_filter.get() else "All"
        
        if not self.category_filter.cget("values"):
            categories = list(set(item['category'] for item in all_items if item.get('category')))
            categories.sort()
            self.category_filter.configure(values=["All"] + categories)
        
        filtered_items = []
        for item in all_items:
            name = item['name'].lower()
            category = item['category']
            
            if (search_term in name or search_term in category.lower()) and \
               (selected_category == "All" or category == selected_category):
                filtered_items.append(item)
    
        if not filtered_items:
            ctk.CTkLabel(self.gallery_frame, text="No matching items found", font=("Arial", 14)).pack(pady=40)
            return
        
        self.gallery_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        col = 0
        row = 0
        for item in filtered_items:
            if not self.matches_gender_filter(item):
                continue
            
            self.create_item_card(item, self.gallery_frame, row, col)
            
            col += 1
            if col > 2:
                col = 0
                row += 1


    def matches_gender_filter(self, item):
        """Check if item matches student's gender (or is for All)."""
        # For Apparel & Uniforms, check gender targeting
        if item['category'] == "Apparel & Uniforms":
            # For now, show all apparel items
            return True
        else:
            # Non-apparel items are for everyone
            return True            

    
    def create_item_card(self, item, parent, row, col):
        """Create a card widget for an inventory item with enhanced styling."""
        card = ctk.CTkFrame(parent, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")
        
        photo_frame = ctk.CTkFrame(card, fg_color="transparent", height=200, corner_radius=10)
        photo_frame.pack(fill="x", padx=10, pady=10)
        photo_frame.pack_propagate(False)
        
        photo_label = ctk.CTkLabel(photo_frame, text="📷 No Photo", text_color="#9ca3af", font=("Segoe UI", 12))
        photo_label.pack(expand=True, fill="both") 
        
        try:
            photo = self.controller.db.fetch_product_photo(item['item_id'])
            if photo and photo.get('url'):
                try:
                    img = Image.open(photo['url'])
                    # Use thumbnail to keep the perfect 1:1 square shape without cropping!
                    img.thumbnail((200, 200), Image.Resampling.LANCZOS)
                    ctk_img = ctk.CTkImage(light_image=img, size=img.size)
                    photo_label.configure(image=ctk_img, text="")
                except Exception as e:
                    photo_label.configure(text="❌ Photo unavailable")
        except Exception as e:
            photo_label.configure(text="❌ Error loading photo")
        
        # Item info section
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        
        ctk.CTkLabel(info_frame, text=item['name'], font=("Segoe UI", 13, "bold"), 
                    text_color="#1f2937", wraplength=190, justify="left").pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(info_frame, text=item['category'], font=("Segoe UI", 10), 
                    text_color="#9ca3af").pack(anchor="w", pady=(0, 8))
        
        try:
            if item['category'] == "Apparel & Uniforms":
                size_stock = self.controller.db.fetch_size_stock(item['item_id'])
                if size_stock:
                    # Size Grid Containers
                    sizes_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
                    sizes_frame.pack(fill="x", pady=(0, 8))
                    
                    sizes = ['xs', 's', 'm', 'l', 'xl', 'xxl']
                    for i, s in enumerate(sizes):
                        qty = size_stock.get(s, 0) or 0
                        r, c = i // 3, i % 3 # Creates a 2x3 grid
                        
                        if qty == 0:
                            bg_color, text_color = "#fee2e2", "#ef4444" # Red
                        elif qty <= 10:
                            bg_color, text_color = "#ffedd5", "#ea580c" # Orange
                        else:
                            bg_color, text_color = "#f3f4f6", "#4b5563" # Gray
                            
                        badge = ctk.CTkFrame(sizes_frame, fg_color=bg_color, corner_radius=6)
                        badge.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
                        sizes_frame.grid_columnconfigure(c, weight=1)
                        
                        ctk.CTkLabel(badge, text=f"{s.upper()}: {qty}", font=("Segoe UI", 9, "bold"), text_color=text_color).pack(padx=2, pady=2)
                else:
                    ctk.CTkLabel(info_frame, text="⚠️ Stock: Unknown", font=("Segoe UI", 11)).pack(anchor="w", pady=(0, 8))
            else:
                quantity = item.get('quantity', 0)
                if quantity == 0:
                    stock_icon, stock_color = "❌", "#ef4444"
                    stock_text = "Out of Stock"
                elif quantity <= 10:
                    stock_icon, stock_color = "⚠️", "#f59e0b"
                    stock_text = f"Low Stock: {quantity}"
                else:
                    stock_icon, stock_color = "✓", "#10b981"
                    stock_text = f"Available: {quantity}"
                ctk.CTkLabel(info_frame, text=f"{stock_icon} {stock_text}", font=("Segoe UI", 11, "bold"), 
                            text_color=stock_color).pack(anchor="w", pady=(0, 8))
        except Exception as e:
            ctk.CTkLabel(info_frame, text="⚠️ Stock: Error", font=("Segoe UI", 11), text_color="#6b7280").pack(anchor="w", pady=(0, 8))
        
        is_verified = self.controller.current_user and self.controller.current_user.get('status') == 'verified'
        
        if is_verified:
            btn_text = "📦 Request Item"
            btn_fg = "#3b82f6"
            btn_hover = "#2563eb"
            btn_state = "normal"
        else:
            btn_text = "⏳ Pending Verification"
            btn_fg = "#9ca3af"
            btn_hover = "#9ca3af"
            btn_state = "disabled"
        
        btn_request = ctk.CTkButton(
            card,
            text=btn_text,
            state=btn_state,
            corner_radius=8,
            font=("Segoe UI", 11, "bold"),
            fg_color=btn_fg,
            hover_color=btn_hover,
            command=lambda i=item: self.request_item(i)
        )
        btn_request.pack(fill="x", padx=12, pady=(0, 12))
    
    def request_item(self, item):

        if not self.controller.current_user or self.controller.current_user.get('status') != 'verified':
            messagebox.showerror("⏳ Not Verified", "Your account must be verified by an administrator before requesting items.")
            return

        request_win = ctk.CTkToplevel(self)
        request_win.title(f"📦 Request {item['name']}")
        request_win.geometry("550x750")
        request_win.grab_set()
        request_win.configure(fg_color="#f8fafc")
        
        main_container = ctk.CTkFrame(request_win, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=25, pady=25)

        header_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(header_frame, text=f"📦 Requesting {item['name']}", font=("Segoe UI", 20, "bold"), text_color="#1e40af").pack(anchor="w")
        
        content_frame = ctk.CTkScrollableFrame(main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, pady=(0, 20))

        stock_frame = ctk.CTkFrame(content_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        stock_frame.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(stock_frame, text="📊 Inventory Stock Status", font=("Segoe UI", 13, "bold"), text_color="#1e40af").pack(anchor="w", padx=20, pady=(15, 10))
        
        size_stocks = self.controller.db.fetch_size_stock(item['item_id'])
        if size_stocks:
            stock_info_frame = ctk.CTkFrame(stock_frame, fg_color="transparent")
            stock_info_frame.pack(fill="x", padx=20, pady=(0, 15))
            for i, (size_key, label) in enumerate([('xs', 'XS'), ('s', 'S'), ('m', 'M'), ('l', 'L'), ('xl', 'XL'), ('xxl', 'XXL')]):
                qty = size_stocks.get(size_key, 0) or 0
                r, c = i // 3, i % 3
                stock_color = "#10b981" if qty > 0 else "#ef4444"
                ctk.CTkLabel(stock_info_frame, text=f"{label}: {qty}", font=("Segoe UI", 11, "bold"), text_color=stock_color).grid(row=r, column=c, padx=15, pady=5, sticky="w")
        else:
            quantity = item.get('quantity', 0)
            stock_color = "#10b981" if quantity > 0 else "#ef4444"
            ctk.CTkLabel(stock_frame, text=f"Available Stock: {quantity}", font=("Segoe UI", 12, "bold"), text_color=stock_color).pack(anchor="w", padx=20, pady=(0, 15))
        form_frame = ctk.CTkFrame(content_frame, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        form_frame.pack(fill="x")
        
        photo_container = ctk.CTkFrame(form_frame, fg_color="transparent")
        photo_container.pack(fill="x", pady=(20, 5), padx=20)
        
        photo_label = ctk.CTkLabel(photo_container, text="Loading image...", text_color="#9ca3af")
        photo_label.pack(expand=True)
        
        try:
            photo_data = self.controller.db.fetch_product_photo(item['item_id'])
            if photo_data and photo_data.get('url'):
                img = Image.open(photo_data['url'])
                img.thumbnail((150, 150), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, size=img.size)
                photo_label.configure(image=ctk_img, text="")
                photo_label.image = ctk_img  # Keep a reference to prevent garbage collection
            else:
                photo_label.configure(text="📷 No Photo Available", font=("Segoe UI", 12))
        except Exception as e:
            photo_label.configure(text="❌ Error loading photo", font=("Segoe UI", 12))

        qty_var = tk.IntVar(value=1)
        ctk.CTkLabel(form_frame, text="Quantity Requested:", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        tk.Spinbox(form_frame, from_=1, to=100, textvariable=qty_var, font=("Segoe UI", 12)).pack(anchor="w", padx=20, pady=(0, 15))

        size_var = tk.StringVar(value="")
        is_apparel = item['category'] in ["Apparel & Uniforms", "School Merchandise"]
        if is_apparel:
            ctk.CTkLabel(form_frame, text="📏 Select Size:", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(0, 5))
            size_combo = ctk.CTkComboBox(form_frame, values=["XS", "S", "M", "L", "XL", "XXL"], variable=size_var, state="readonly", height=36)
            size_combo.pack(fill="x", padx=20, pady=(0, 15))
            size_combo.set("M")

        notes_text = ctk.CTkTextbox(form_frame, height=80, font=("Segoe UI", 11))
        ctk.CTkLabel(form_frame, text="📝 Additional Notes:", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(0, 5))
        notes_text.pack(fill="x", padx=20, pady=(0, 20))

        def submit_request():
            try: qty = int(qty_var.get())
            except ValueError: return messagebox.showerror("❌ Error", "Quantity must be a number")
                
            size = size_var.get() if is_apparel else None
            notes = notes_text.get("1.0", "end-1c").strip()

            if is_apparel and not size:
                return messagebox.showwarning("⚠️ Warning", "Please select a size.")

            existing_reqs = self.controller.db.fetch_supply_requests(self.student_data['student_id'])
            for req in existing_reqs:
                if req.get('item_id') == item['item_id'] and req.get('size_requested') == size and req['status'] in ['Pending', 'Waiting Stock', 'Approved']:
                    return messagebox.showwarning("⚠️ Active Request", f"You already have an active request for {item['name']} (Size: {size or 'N/A'}). Please wait for it to complete.")

            size_text = f" (Size: {size})" if size else ""
            confirm = messagebox.askyesno(
                "❓ Confirm Request", 
                f"Are you sure you want to request {qty}x {item['name']}{size_text}?"
            )
            
            if not confirm:
                return 

            if self.controller.db.create_supply_request(self.student_data['student_id'], item['item_id'], qty, size, notes):
            
                messagebox.showinfo(
                    "✅ Success", 
                    f"Your request for {item['name']} has been submitted successfully!\nThe Admin has been notified."
                )
                
                request_win.destroy()
                self.refresh_dashboard()
            else:
                messagebox.showerror("❌ Error", "Failed to submit request")

        btn_container = ctk.CTkFrame(main_container, fg_color="transparent")
        btn_container.pack(fill="x", pady=(0, 0))
        ctk.CTkButton(btn_container, text="← Cancel", fg_color="#6b7280", hover_color="#4b5563", height=42, command=request_win.destroy).pack(side="left", padx=(0, 10), expand=True, fill="x")
        ctk.CTkButton(btn_container, text="✓ Submit Request", fg_color="#3b82f6", hover_color="#2563eb", height=42, command=submit_request).pack(side="right", expand=True, fill="x")

    
    def open_change_password_window(self):
        """Opens window for student to change their own password with professional styling."""
        modal = ctk.CTkToplevel(self)
        modal.title("🔒 Change Password")
        modal.geometry("480x550") 
        modal.grab_set()
        modal.configure(fg_color="#f8fafc")
        
        container = ctk.CTkFrame(modal, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=30)

        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 30)) # Increased bottom padding
        ctk.CTkLabel(header_frame, text="🔒 Change Your Password", font=("Segoe UI", 20, "bold"), text_color="#1e40af").pack(anchor="w")
        ctk.CTkLabel(header_frame, text="Keep your account secure", font=("Segoe UI", 11), text_color="#9ca3af").pack(anchor="w", pady=(4, 0))
        
        form_frame = ctk.CTkFrame(container, fg_color="white", corner_radius=12, border_width=1, border_color="#e5e7eb")
        form_frame.pack(fill="both", expand=True, pady=(0, 25))
        
        ctk.CTkLabel(form_frame, text="🔑 Current Password", font=("Segoe UI", 12, "bold"), text_color="#1e40af").pack(anchor="w", padx=20, pady=(25, 8))
        ent_current = ctk.CTkEntry(form_frame, show="•", height=44, placeholder_text="Enter current password", font=("Segoe UI", 11))
        ent_current.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkLabel(form_frame, text="🔐 New Password", font=("Segoe UI", 12, "bold"), text_color="#1e40af").pack(anchor="w", padx=20, pady=(5, 8))
        ent_new = ctk.CTkEntry(form_frame, show="•", height=44, placeholder_text="Enter new password", font=("Segoe UI", 11))
        ent_new.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkLabel(form_frame, text="✓ Confirm Password", font=("Segoe UI", 12, "bold"), text_color="#1e40af").pack(anchor="w", padx=20, pady=(5, 8))
        ent_confirm = ctk.CTkEntry(form_frame, show="•", height=44, placeholder_text="Confirm your new password", font=("Segoe UI", 11))
        ent_confirm.pack(fill="x", padx=20, pady=(0, 25))
        
        def save_password():    
            current_password = ent_current.get()
            new_password = ent_new.get()
            confirm_password = ent_confirm.get()
            
            if not all([current_password, new_password, confirm_password]):
                messagebox.showwarning("⚠️ Warning", "All fields are required.")
                return
            
            if new_password != confirm_password:
                messagebox.showerror("❌ Error", "New passwords do not match.")
                return
            
            if len(new_password) < 6:
                messagebox.showwarning("⚠️ Warning", "Password must be at least 6 characters.")
                return
            
            user = self.controller.db.verify_login(self.controller.current_user['username'], current_password)
            if not user:
                messagebox.showerror("❌ Error", "Current password is incorrect.")
                return
            
            if self.controller.db.change_user_password(self.controller.current_user['user_id'], new_password):
                messagebox.showinfo("✅ Success", "Password changed successfully!")
                modal.destroy()
            else:
                messagebox.showerror("❌ Error", "Failed to change password.")
        
        btn_frame = container
        ctk.CTkButton(btn_frame, text="← Cancel", fg_color="#6b7280", hover_color="#4b5563", height=48,
                     font=("Segoe UI", 12, "bold"), command=modal.destroy).pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(btn_frame, text="✓ Save New Password", fg_color="#10b981", hover_color="#059669", height=48,
                     font=("Segoe UI", 12, "bold"), command=save_password).pack(fill="x")
        
    def show_faq_modal(self):
        """Displays a scrollable modal with frequently asked questions."""
        faq_window = ctk.CTkToplevel(self)
        faq_window.title("Frequently Asked Questions")
        faq_window.geometry("600x650")
        faq_window.grab_set()  # Forces focus on this window
        faq_window.attributes('-topmost', True)
        faq_window.configure(fg_color="#f8fafc")

        # Header
        header_frame = ctk.CTkFrame(faq_window, fg_color="#1e40af", corner_radius=0, height=60)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)
        ctk.CTkLabel(header_frame, text="❔ Help & FAQ", font=("Segoe UI", 20, "bold"), text_color="white").pack(pady=15, padx=20, anchor="w")

        # Scrollable Content Area
        scroll_frame = ctk.CTkScrollableFrame(faq_window, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # The FAQ Data
        faqs = [
            ("1. How do I request an item?", 
             "Navigate to the 'Browse Supplies' tab, find your desired item, and click 'Request'. If you are requesting apparel, be sure to select your size. Once submitted, the admin will be notified."),
            
            ("2. How do I claim my approved request?", 
             "Once your request status changes to 'Approved', proceed to the School Supply Room. You must bring: your Student ID, a printed copy of your receipt, and your Account Ledger from the SMS."),
            
            ("3. Can I request an out-of-stock item?", 
             "Yes, but your request will be marked as 'Waiting Stock'. You will need to wait until the inventory is replenished. The admin will notify you and approve your request once the item is available."),
            
            ("4. Where can I view my claimed items?", 
             "Go to the 'History' tab to view all of your completed transactions and past distributions from the Supply Room."),
            
            ("5. Can I go to the Supply Room if my request is 'Pending'?", 
             "Please do not go to the Supply Room while your request is pending. The admin needs this time to properly prepare and check the condition of your requested items. Please wait until your status changes to 'Approved'."),
            
            ("6. What should I do if my request is 'Waiting Stock'?", 
             "For accessories (like ID laces or exam booklets), please wait for a notification that they are back in stock. For apparel, you may visit the Supply Room to check if a different, available size might fit you instead."),
            
            ("7. Can someone else claim my requested item for me?", 
             "Yes. Your representative must bring an Authorization Letter (signed by you), along with your printed receipt and your SMS Account Ledger."),
            
            ("8. What if my request has been pending for a long time?", 
             "If your request remains 'Pending' for more than one week, you may visit the Supply Room to follow up in person. Please bring your required documents (ID, receipt, and ledger) when you go.")
        ]

        # Dynamically generate the FAQ UI
        for question, answer in faqs:
            card = ctk.CTkFrame(scroll_frame, fg_color="white", corner_radius=10, border_width=1, border_color="#e5e7eb")
            card.pack(fill="x", pady=(0, 15))
            
            # Question (Bold, Blue)
            ctk.CTkLabel(card, text=question, font=("Segoe UI", 14, "bold"), text_color="#1e40af", 
                         wraplength=500, justify="left").pack(anchor="w", padx=15, pady=(10, 5))
            
            # Answer (Regular, Gray)
            ctk.CTkLabel(card, text=answer, font=("Segoe UI", 13), text_color="#4b5563", 
                         wraplength=500, justify="left").pack(anchor="w", padx=15, pady=(0, 12))

        # Close Button at the bottom
        ctk.CTkButton(faq_window, text="Close", fg_color="#64748b", hover_color="#475569", 
                      height=40, font=("Segoe UI", 13, "bold"), command=faq_window.destroy).pack(pady=(0, 20))    