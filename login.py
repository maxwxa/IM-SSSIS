import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image
import os

class LoginView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_columnconfigure(0, weight=1) 
        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)
        
        
        self.left_panel = ctk.CTkFrame(self, fg_color=("#1e40af", "#0f2847"), corner_radius=0)
        self.left_panel.grid(row=0, column=0, sticky="nsew")
        
        self.left_panel.grid_columnconfigure(0, weight=1)
        self.left_panel.grid_rowconfigure((0, 4), weight=1)
        
        try:
            logo_img = ctk.CTkImage(light_image=Image.open("assets/SSSIS_Logo.png"),
                                    dark_image=Image.open("assets/SSSIS_Logo.png"),
                                    size=(250, 250))
            self.icon_label = ctk.CTkLabel(self.left_panel, image=logo_img, text="")
        except Exception as e:
            print(f"Error loading logo in LoginView: {e}")
            self.icon_label = ctk.CTkLabel(self.left_panel, text="📦", font=("Arial", 120), text_color="white")
            
        self.icon_label.grid(row=1, column=0, pady=(0, 30))
        
        self.welcome_label = ctk.CTkLabel(self.left_panel, text="Smart School Supply Inventory System", 
                                         font=("Segoe UI", 44, "bold"), text_color="white")
        self.welcome_label.grid(row=2, column=0, pady=(0, 15))
        
        self.desc_label = ctk.CTkLabel(self.left_panel, 
                                      text="A Smart Solution for Managing School Supply Inventory\n\n"
                                           "✓ Manage supplies efficiently\n"
                                           "✓ Track inventory in real-time\n"
                                           "✓ Process requests seamlessly", 
                                      font=("Segoe UI", 15), text_color="#e0e7ff", justify="center")
        self.desc_label.grid(row=3, column=0, pady=20)
        
        self.right_panel = ctk.CTkFrame(self, fg_color="#f8fafc")
        self.right_panel.grid(row=0, column=1, sticky="nsew")
        
        self.right_panel.grid_columnconfigure(0, weight=1)
        self.right_panel.grid_rowconfigure(0, weight=1)
        
        self.login_card = ctk.CTkFrame(self.right_panel, fg_color="white", corner_radius=20, 
                                      border_width=1, border_color="#e5e7eb")
        self.login_card.grid(row=0, column=0, padx=50, pady=50)
        self.login_card.grid_columnconfigure(0, weight=1)
        
        # Title in card
        self.form_title = ctk.CTkLabel(self.login_card, text="🔐 Sign In", 
                                      font=("Segoe UI", 32, "bold"), text_color="#1e40af")
        self.form_title.grid(row=0, column=0, pady=(40, 10), padx=40)
        
        self.form_subtitle = ctk.CTkLabel(self.login_card, text="Access your account", 
                                         font=("Segoe UI", 13), text_color="#6b7280")
        self.form_subtitle.grid(row=1, column=0, pady=(0, 30), padx=40)
        
        # Username field with icon
        username_frame = ctk.CTkFrame(self.login_card, fg_color="transparent")
        username_frame.grid(row=2, column=0, sticky="w", padx=40, pady=(0, 8))
        ctk.CTkLabel(username_frame, text="👤 Username", font=("Segoe UI", 12, "bold"), text_color="#1f2937").pack(side="left")
        
        self.username_entry = ctk.CTkEntry(self.login_card, placeholder_text="Enter your username", 
                                          width=360, height=45, corner_radius=10, 
                                          border_width=1, border_color="#d1d5db",
                                          font=("Segoe UI", 12))
        self.username_entry.grid(row=3, column=0, pady=(0, 20), padx=40)
        
        password_frame = ctk.CTkFrame(self.login_card, fg_color="transparent")
        password_frame.grid(row=4, column=0, sticky="w", padx=40, pady=(0, 8))
        ctk.CTkLabel(password_frame, text="🔑 Password", font=("Segoe UI", 12, "bold"), text_color="#1f2937").pack(side="left")
        
        self.password_entry = ctk.CTkEntry(self.login_card, placeholder_text="Enter your password", 
                                          show="*", width=360, height=45, corner_radius=10,
                                          border_width=1, border_color="#d1d5db",
                                          font=("Segoe UI", 12))
        self.password_entry.grid(row=5, column=0, pady=(0, 15), padx=40)
        
        self.actions_frame = ctk.CTkFrame(self.login_card, fg_color="transparent")
        self.actions_frame.grid(row=6, column=0, sticky="ew", padx=40, pady=(0, 30))
        self.actions_frame.grid_columnconfigure(1, weight=1)
        
        self.show_password_var = ctk.BooleanVar()
        self.show_password_check = ctk.CTkCheckBox(self.actions_frame, text="Show password", 
                                                  variable=self.show_password_var,
                                                  command=self.toggle_password,
                                                  font=("Segoe UI", 11))
        self.show_password_check.grid(row=0, column=0, sticky="w")
        
        self.login_button = ctk.CTkButton(self.login_card, text="🔓 Sign In", 
                                         width=360, height=50, corner_radius=10,
                                         font=("Segoe UI", 15, "bold"),
                                         fg_color="#1e40af", hover_color="#1e3a8a",
                                         command=self.attempt_login)
        self.login_button.grid(row=7, column=0, pady=(0, 20), padx=40)
        
        divider = ctk.CTkFrame(self.login_card, fg_color="#e5e7eb", height=1)
        divider.grid(row=8, column=0, sticky="ew", padx=40, pady=15)
        
        self.register_prompt = ctk.CTkLabel(self.login_card, text="New to S.S.S.I.S?", 
                                           font=("Segoe UI", 12), text_color="#6b7280")
        self.register_prompt.grid(row=9, column=0, pady=(0, 8))
        
        self.register_btn = ctk.CTkButton(self.login_card, text="📝 Create Account", 
                                         fg_color="transparent", border_width=2,
                                         border_color="#1e40af", text_color="#1e40af",
                                         hover_color="#f0f4ff",
                                         width=360, height=45, corner_radius=10,
                                         font=("Segoe UI", 13, "bold"),
                                         command=lambda: self.controller.show_frame("RegisterView"))
        self.register_btn.grid(row=10, column=0, pady=(0, 40), padx=40) 

    def toggle_password(self):
        if self.show_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    def attempt_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Input Error", "Please fill in all fields")
            return
            
        user = self.controller.db.verify_login(username, password)
        
        if user:
            if user.get('status') == 'pending':
                messagebox.showwarning("Account Pending", "Your account is pending verification.\nPlease contact an administrator.")
                return
            elif user.get('status') == 'disabled':
                messagebox.showerror("Account Disabled", "Your account has been disabled.")
                return
            
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            
            self.controller.login_user(user)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")