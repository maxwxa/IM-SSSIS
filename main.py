import tkinter as tk
import customtkinter as ctk
from PIL import Image
from db_manager import DatabaseManager

from setup_database import initialize_system_database
from login import LoginView
from register import RegisterView
from admin_dashboard import AdminDashboard
from student_dashboard import StudentDashboard

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("S.S.S.I.S - Smart School Supply Inventory System") 
        self.withdraw()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        try:
            self.state('zoomed')
        except:
            self.attributes('-zoomed', True)
        
        self.loading_frame = ctk.CTkFrame(self, fg_color="#f8fafc") 
        self.loading_frame.pack(fill="both", expand=True)
        self.loading_frame.grid_columnconfigure(0, weight=1)
        self.loading_frame.grid_rowconfigure(0, weight=1)
        self.loading_frame.grid_rowconfigure(2, weight=1)
        
        center_content = ctk.CTkFrame(self.loading_frame, fg_color="transparent")
        center_content.grid(row=1, column=0)
        
        try:
            logo_img = ctk.CTkImage(light_image=Image.open("assets/SSSIS_Loading.png"),
                                    dark_image=Image.open("assets/SSSIS_Loading.png"),
                                    size=(250, 250))
            self.logo_label = ctk.CTkLabel(center_content, image=logo_img, text="")
        except Exception as e:
            print(f"Error loading logo: {e}")
            self.logo_label = ctk.CTkLabel(center_content, text="📦", font=("Arial", 100))
            
        self.logo_label.pack(pady=(0, 25))

        self.app_subtitle = ctk.CTkLabel(center_content, text="Smart School Supply Inventory System", 
                                         font=("Segoe UI", 22), text_color="#1053d8")
        self.app_subtitle.pack(pady=(0, 50))
    
        self.status_label = ctk.CTkLabel(center_content, text="Initializing system...", 
                                         font=("Segoe UI", 14, "bold"), text_color="#3b82f6")
        self.status_label.pack(pady=(0, 10))
        
        self.progress = ctk.CTkProgressBar(center_content, width=400, height=10, 
                                           progress_color="#3b82f6", fg_color="#e5e7eb")
        self.progress.pack()
        self.progress.set(0)
        
        self.after(200, self.deiconify)
        
        self.db = None
        self.current_user = None 
        self.frames = {}
        self.container = None
        
        self.after(500, self.start_loading)
        

    def start_loading(self):
        """Step-by-step loading to keep UI responsive."""
        self.status_label.configure(text="Connecting to database...")
        self.progress.set(0.1)
        self.update_idletasks()

        initialize_system_database()
        
        try:
            self.db = DatabaseManager()
        except Exception as e:
            print(f"Database error: {e}")
            
        self.progress.set(0.2)
        self.after(200, self.load_views_sequentially, 0)

    def load_views_sequentially(self, index):
        """Loads each view one by one with UI updates."""
        classes = (LoginView, RegisterView, AdminDashboard, StudentDashboard)
        total = len(classes)
        
        if index == 0:
        
            self.container = ctk.CTkFrame(self)
            self.container.grid_rowconfigure(0, weight=1)
            self.container.grid_columnconfigure(0, weight=1)

        if index < total:
            F = classes[index]
            page_name = F.__name__
            self.status_label.configure(text=f"Loading components: {page_name}...")
            
            current_progress = 0.2 + (0.7 * (index / total))
            self.progress.set(current_progress)
            self.update_idletasks()
            
            try:
                frame = F(parent=self.container, controller=self)
                self.frames[page_name] = frame
                frame.grid(row=0, column=0, sticky="nsew")
            except Exception as e:
                print(f"Error loading {page_name}: {e}")
            
            self.after(100, self.load_views_sequentially, index + 1)
        else:
            self.progress.set(1.0)
            self.status_label.configure(text="Ready!")
            self.update_idletasks()
            self.after(600, self.complete_loading)

    def complete_loading(self):
        """Transitions from loading screen to LoginView."""
        self.loading_frame.destroy()
        self.container.pack(fill="both", expand=True)
        self.show_frame("LoginView")
        
        self.state('zoomed')

    def setup_frames(self):
        """Deprecated: Frames are now set up via load_views_sequentially."""
        pass

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        
        if page_name == "StudentDashboard" and hasattr(frame, 'initialize_if_needed'):
            frame.initialize_if_needed()

        if hasattr(frame, 'initialize_if_needed'):
            frame.initialize_if_needed()    
    
    def login_user(self, user_data):
        """Called by login.py when credentials match."""
        self.current_user = user_data 
        
        if self.current_user['role'] == 'admin':
            self.show_frame("AdminDashboard")
        elif self.current_user['role'] == 'student':
            self.show_frame("StudentDashboard")

    def logout_user(self):
        """Wipes session data and returns to login."""
        self.current_user = None 
        
        for frame in self.frames.values():
            if hasattr(frame, 'is_initialized'):
                frame.is_initialized = False
                
        self.show_frame("LoginView")

if __name__ == "__main__":
    app = App()
    app.mainloop()