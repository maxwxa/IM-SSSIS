import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from departments_courses import get_departments, get_courses_by_department

class RegisterView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#f8fafc")
        self.controller = controller
        
        self.main_container = ctk.CTkFrame(self, fg_color="white", corner_radius=20, border_width=1, border_color="#e5e7eb")
        self.main_container.pack(expand=True, padx=20, pady=20)
        
        self.title_label = ctk.CTkLabel(self.main_container, text="📝 Create Your Account", 
                                       font=("Segoe UI", 28, "bold"), text_color="#1e40af")
        self.title_label.pack(pady=(25, 5))
        
        self.subtitle_label = ctk.CTkLabel(self.main_container, text="Enter your details to register as a student", 
                                          font=("Segoe UI", 13), text_color="#6b7280")
        self.subtitle_label.pack(pady=(0, 20))
        
        form_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        form_frame.pack(fill="x", padx=30)
        form_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        ctk.CTkLabel(form_frame, text="🔐 Account & Contact", font=("Segoe UI", 15, "bold"), text_color="#1e40af").grid(row=0, column=0, columnspan=3, sticky="w", padx=10, pady=(5, 0))
        
        self.entry_username = self.create_field(form_frame, "👤 Username", 1, 0, placeholder_text="Enter username")
        self.entry_email = self.create_field(form_frame, "📧 Email Address", 1, 1, placeholder_text="Enter email")
        self.entry_contact = self.create_field(form_frame, "📱 Contact Number", 1, 2, placeholder_text="Enter contact number")
        
        self.entry_password = self.create_field(form_frame, "🔑 Password", 2, 0, placeholder_text="Create password", show="*")
        self.entry_confirm_password = self.create_field(form_frame, "✓ Confirm Password", 2, 1, placeholder_text="Confirm password", show="*")
        self.combo_gender = self.create_field(form_frame, "⚧ Gender", 2, 2, widget_type="combo", values=["Male", "Female", "Other", "Prefer not to say"])
        self.combo_gender.set("Select Gender")
        
        ctk.CTkLabel(form_frame, text="🎓 Personal & Academic Info", font=("Segoe UI", 15, "bold"), text_color="#1e40af").grid(row=3, column=0, columnspan=3, sticky="w", padx=10, pady=(15, 0))
        
        self.entry_firstname = self.create_field(form_frame, "📛 First Name", 4, 0, placeholder_text="Enter first name")
        self.entry_lastname = self.create_field(form_frame, "📛 Last Name", 4, 1, placeholder_text="Enter last name")
        self.entry_student_num = self.create_field(form_frame, "🆔 Student Number", 4, 2, placeholder_text="Enter student number")
        
        self.combo_department = self.create_field(form_frame, "🏫 Department", 5, 0, colspan=1, widget_type="combo", values=get_departments(), command=self.update_courses)
        self.combo_department.set("Select Department")
        
        self.combo_course = self.create_field(form_frame, "📚 Course", 5, 1, colspan=2, widget_type="combo", values=[])
        self.combo_course.set("Select Course")

        button_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        button_frame.pack(fill="x", padx=40, pady=(25, 30))
        button_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.login_btn = ctk.CTkButton(button_frame, text="← Back to Login", height=45, corner_radius=8, 
                                       font=("Segoe UI", 14, "bold"), fg_color="transparent", border_width=2, 
                                       border_color="#1e40af", text_color="#1e40af", hover_color="#f0f4ff", 
                                       command=lambda: self.controller.show_frame("LoginView"))
        self.login_btn.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.register_btn = ctk.CTkButton(button_frame, text="✓ Register Now", height=45, corner_radius=8, 
                                          font=("Segoe UI", 14, "bold"), fg_color="#22c55e", hover_color="#16a34a", 
                                          command=self.attempt_register)
        self.register_btn.grid(row=0, column=1, padx=(10, 0), sticky="ew")

    def create_field(self, parent, label_text, row, col, colspan=1, widget_type="entry", **kwargs):
        """Helper method to compactly stack labels right on top of their inputs."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, columnspan=colspan, padx=8, pady=5, sticky="ew")
        
        ctk.CTkLabel(frame, text=label_text, font=("Segoe UI", 12, "bold"), text_color="#1f2937").pack(anchor="w", pady=(0, 2))
        
        if widget_type == "entry":
            widget = ctk.CTkEntry(frame, height=35, font=("Segoe UI", 12), **kwargs)
        elif widget_type == "combo":
            widget = ctk.CTkComboBox(frame, height=35, font=("Segoe UI", 12), **kwargs)
            
        widget.pack(fill="x")
        return widget

    def update_courses(self, department):
        courses = get_courses_by_department(department)
        self.combo_course.configure(values=courses)
        self.combo_course.set("Select Course")

    def attempt_register(self):
        username = self.entry_username.get().strip()
        email = self.entry_email.get().strip()
        password = self.entry_password.get().strip()
        confirm_password = self.entry_confirm_password.get().strip()
        contact = self.entry_contact.get().strip()
        firstname = self.entry_firstname.get().strip()
        lastname = self.entry_lastname.get().strip()
        student_num = self.entry_student_num.get().strip()
        gender = self.combo_gender.get()
        department = self.combo_department.get()
        course = self.combo_course.get()
        
        if not all([username, email, password, confirm_password, contact, firstname, lastname, student_num]) or \
           gender == "Select Gender" or department == "Select Department" or course == "Select Course":
            messagebox.showerror("Incomplete Form", "Please fill in all fields.")
            return
            
        if password != confirm_password:
            messagebox.showerror("Password Mismatch", "Passwords do not match.")
            return
        
        if self.controller.db.fetch_user_by_username(username):
            messagebox.showerror("Username Exists", "This username is already taken.")
            return
        
        if "@" not in email or "." not in email:
            messagebox.showerror("Invalid Email", "Please enter a valid email address.")
            return
        
        user_id = self.controller.db.create_user(username, email, password, contact, role="student")
        
        if not user_id:
            messagebox.showerror("Registration Error", "Failed to create account.")
            return
        
        if not self.controller.db.create_student(user_id, firstname, lastname, student_num, gender, course, department):
            messagebox.showerror("Registration Error", "Failed to create student profile.")
            return
        
        messagebox.showinfo("Success", "Registration successful! Your account is pending verification.")
        self.clear_form()
        self.controller.show_frame("LoginView")
    
    def clear_form(self):
        self.entry_username.delete(0, tk.END)
        self.entry_email.delete(0, tk.END)
        self.entry_password.delete(0, tk.END)
        self.entry_confirm_password.delete(0, tk.END)
        self.entry_contact.delete(0, tk.END)
        self.entry_firstname.delete(0, tk.END)
        self.entry_lastname.delete(0, tk.END)
        self.entry_student_num.delete(0, tk.END)
        self.combo_gender.set("Select Gender")
        self.combo_department.set("Select Department")
        self.combo_course.set("Select Course")