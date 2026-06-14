import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from departments_courses import get_departments, get_courses_by_department

class RegisterView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#f8fafc")
        self.controller = controller
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.scroll_canvas = ctk.CTkScrollableFrame(self, fg_color="white", width=660, corner_radius=20,
                                                   border_width=1, border_color="#e5e7eb")
        self.scroll_canvas.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.scroll_canvas.grid_columnconfigure(0, weight=1)
        
        self.title_label = ctk.CTkLabel(self.scroll_canvas, text="📝 Create Your Account", 
                                       font=("Segoe UI", 28, "bold"), text_color="#1e40af")
        self.title_label.grid(row=0, column=0, pady=(25, 5))
        
        self.subtitle_label = ctk.CTkLabel(self.scroll_canvas, text="Enter your details to register as a student", 
                                          font=("Segoe UI", 13), text_color="#6b7280")
        self.subtitle_label.grid(row=1, column=0, pady=(0, 20))
        
        form_frame = ctk.CTkFrame(self.scroll_canvas, fg_color="transparent")
        form_frame.grid(row=2, column=0, padx=35, sticky="ew")
        form_frame.grid_columnconfigure((0, 1), weight=1)
        
        label_font = ("Segoe UI", 12, "bold")
        entry_font = ("Segoe UI", 12)
        half_width = 270
        full_width = 560

        ctk.CTkLabel(form_frame, text="🔐 Account Information", font=("Segoe UI", 15, "bold"), text_color="#1e40af").grid(row=0, column=0, columnspan=2, sticky="w", pady=(10, 5))
        ctk.CTkFrame(form_frame, fg_color="#e5e7eb", height=1).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        
        ctk.CTkLabel(form_frame, text="👤 Username", font=label_font, text_color="#1f2937").grid(row=2, column=0, sticky="w", pady=(0, 2))
        self.entry_username = ctk.CTkEntry(form_frame, placeholder_text="Enter username", width=half_width, height=38, corner_radius=8, font=entry_font)
        self.entry_username.grid(row=3, column=0, sticky="w", pady=(0, 12), padx=(0, 10))

        ctk.CTkLabel(form_frame, text="📧 Email Address", font=label_font, text_color="#1f2937").grid(row=2, column=1, sticky="w", pady=(0, 2))
        self.entry_email = ctk.CTkEntry(form_frame, placeholder_text="Enter email", width=half_width, height=38, corner_radius=8, font=entry_font)
        self.entry_email.grid(row=3, column=1, sticky="w", pady=(0, 12))

        ctk.CTkLabel(form_frame, text="🔑 Password", font=label_font, text_color="#1f2937").grid(row=4, column=0, sticky="w", pady=(0, 2))
        self.entry_password = ctk.CTkEntry(form_frame, placeholder_text="Create password", show="*", width=half_width, height=38, corner_radius=8, font=entry_font)
        self.entry_password.grid(row=5, column=0, sticky="w", pady=(0, 12), padx=(0, 10))

        ctk.CTkLabel(form_frame, text="✓ Confirm Password", font=label_font, text_color="#1f2937").grid(row=4, column=1, sticky="w", pady=(0, 2))
        self.entry_confirm_password = ctk.CTkEntry(form_frame, placeholder_text="Confirm password", show="*", width=half_width, height=38, corner_radius=8, font=entry_font)
        self.entry_confirm_password.grid(row=5, column=1, sticky="w", pady=(0, 12))

        ctk.CTkLabel(form_frame, text="📱 Contact Number", font=label_font, text_color="#1f2937").grid(row=6, column=0, columnspan=2, sticky="w", pady=(0, 2))
        self.entry_contact = ctk.CTkEntry(form_frame, placeholder_text="Enter contact number", width=full_width, height=38, corner_radius=8, font=entry_font)
        self.entry_contact.grid(row=7, column=0, columnspan=2, sticky="w", pady=(0, 20))

       
        ctk.CTkLabel(form_frame, text="👤 Personal Information", font=("Segoe UI", 15, "bold"), text_color="#1e40af").grid(row=8, column=0, columnspan=2, sticky="w", pady=(15, 5))
        ctk.CTkFrame(form_frame, fg_color="#e5e7eb", height=1).grid(row=9, column=0, columnspan=2, sticky="ew", pady=(0, 15))

        ctk.CTkLabel(form_frame, text="📛 First Name", font=label_font, text_color="#1f2937").grid(row=10, column=0, sticky="w", pady=(0, 2))
        self.entry_firstname = ctk.CTkEntry(form_frame, placeholder_text="Enter first name", width=half_width, height=38, corner_radius=8, font=entry_font)
        self.entry_firstname.grid(row=11, column=0, sticky="w", pady=(0, 12), padx=(0, 10))

        ctk.CTkLabel(form_frame, text="📛 Last Name", font=label_font, text_color="#1f2937").grid(row=10, column=1, sticky="w", pady=(0, 2))
        self.entry_lastname = ctk.CTkEntry(form_frame, placeholder_text="Enter last name", width=half_width, height=38, corner_radius=8, font=entry_font)
        self.entry_lastname.grid(row=11, column=1, sticky="w", pady=(0, 12))

        ctk.CTkLabel(form_frame, text="🆔 Student Number", font=label_font, text_color="#1f2937").grid(row=12, column=0, sticky="w", pady=(0, 2))
        self.entry_student_num = ctk.CTkEntry(form_frame, placeholder_text="Enter student number", width=half_width, height=38, corner_radius=8, font=entry_font)
        self.entry_student_num.grid(row=13, column=0, sticky="w", pady=(0, 12), padx=(0, 10))

        ctk.CTkLabel(form_frame, text="⚧ Gender", font=label_font, text_color="#1f2937").grid(row=12, column=1, sticky="w", pady=(0, 2))
        self.combo_gender = ctk.CTkComboBox(form_frame, values=["Male", "Female", "Other", "Prefer not to say"], width=half_width, height=38, corner_radius=8, font=entry_font)
        self.combo_gender.grid(row=13, column=1, sticky="w", pady=(0, 20))
        self.combo_gender.set("Select Gender")

        ctk.CTkLabel(form_frame, text="🎓 Academic Information", font=("Segoe UI", 15, "bold"), text_color="#1e40af").grid(row=14, column=0, columnspan=2, sticky="w", pady=(15, 5))
        ctk.CTkFrame(form_frame, fg_color="#e5e7eb", height=1).grid(row=15, column=0, columnspan=2, sticky="ew", pady=(0, 15))

        ctk.CTkLabel(form_frame, text="🏫 Department", font=label_font, text_color="#1f2937").grid(row=16, column=0, columnspan=2, sticky="w", pady=(0, 2))
        self.combo_department = ctk.CTkComboBox(form_frame, values=get_departments(), command=self.update_courses, width=full_width, height=38, corner_radius=8, font=entry_font)
        self.combo_department.grid(row=17, column=0, columnspan=2, sticky="w", pady=(0, 12))
        self.combo_department.set("Select Department")

        ctk.CTkLabel(form_frame, text="📚 Course", font=label_font, text_color="#1f2937").grid(row=18, column=0, columnspan=2, sticky="w", pady=(0, 2))
        self.combo_course = ctk.CTkComboBox(form_frame, values=[], width=full_width, height=38, corner_radius=8, font=entry_font)
        self.combo_course.grid(row=19, column=0, columnspan=2, sticky="w", pady=(0, 30))
        self.combo_course.set("Select Course")

        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.grid(row=20, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        button_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.login_btn = ctk.CTkButton(button_frame, text="← Back to Login", height=45, corner_radius=8, font=("Segoe UI", 14, "bold"), fg_color="transparent", border_width=2, border_color="#1e40af", text_color="#1e40af", hover_color="#f0f4ff", command=lambda: self.controller.show_frame("LoginView"))
        self.login_btn.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.register_btn = ctk.CTkButton(button_frame, text="✓ Register Now", height=45, corner_radius=8, font=("Segoe UI", 14, "bold"), fg_color="#22c55e", hover_color="#16a34a", command=self.attempt_register)
        self.register_btn.grid(row=0, column=1, padx=(10, 0), sticky="ew")

    def update_courses(self, department):
        courses = get_courses_by_department(department)
        self.combo_course.configure(values=courses)
        self.combo_course.set("Select Course")

    def attempt_register(self):
        # Get all inputs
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