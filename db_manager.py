import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.host = os.getenv("DB_HOST")
        self.port = os.getenv("DB_PORT")
        self.user = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        self.database = os.getenv("DB_NAME")
        self.connection = None

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return self.connection.is_connected()
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return False

    def fetch_inventory(self):
        """Example method to get data for the UI."""
        if not self.connect():
            return []
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM INVENTORY_ITEM")
            results = cursor.fetchall()
            return results
        except Error as e:
            print(f"Error fetching inventory: {e}")
            return []


    def verify_login(self, username, password):
        """Checks the database for a matching user and returns their data including role and status."""
        if not self.connect():
            return None
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = "SELECT user_id, username, email, phone_number, role, status FROM USER WHERE username = %s AND password = %s"
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            return user
        except Error as e:
            print(f"Login error: {e}")
            return None
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()
                self.connection.close()

    def fetch_accounts_students(self):
        """Fetches all users and joins their separated student data."""
        if not self.connect(): 
            return []
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT u.user_id, u.username, u.email, u.phone_number, u.role, u.status,
                       s.first_name, s.last_name, s.student_num, s.gender, s.course, s.department 
                FROM USER u
                LEFT JOIN STUDENT s ON u.user_id = s.user_id
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Error as e:
            print(f"Error fetching accounts: {e}")
            return []
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def change_user_password(self, user_id, new_password):
        """Updates the password for a specific user ID."""
        if not self.connect(): 
            return False
            
        try:
            cursor = self.connection.cursor()
            cursor.execute("UPDATE USER SET password = %s WHERE user_id = %s", (new_password, user_id))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Password Update Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def add_user_and_student(self, user_data, student_data=None):
        """Safely inserts a User, and then a Student using the new user_id."""
        if not self.connect(): 
            return False
            
        try:
            cursor = self.connection.cursor()
            
            # 1. Insert the USER account
            user_query = """
                INSERT INTO USER (username, email, password, phone_number, role)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(user_query, (
                user_data['username'], user_data['email'], 
                user_data['password'], user_data['phone_number'], 
                user_data['role']
            ))
            
            new_user_id = cursor.lastrowid 
            
            if user_data['role'] == 'student' and student_data:
                student_query = """
                    INSERT INTO STUDENT (first_name, last_name, student_num, gender, user_id)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(student_query, (
                    student_data['first_name'], student_data['last_name'],
                    student_data['student_num'], student_data['gender'],
                    new_user_id 
                ))
            
            self.connection.commit() 
            return True
            
        except Error as e:
            self.connection.rollback() 
            print(f"Database Transaction Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_user_and_student(self, user_id, user_data, student_data=None):
        """Updates user information and optionally student information."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            
            user_query = """
                UPDATE USER SET username = %s, email = %s, phone_number = %s
                WHERE user_id = %s
            """
            cursor.execute(user_query, (
                user_data['username'], user_data['email'],
                user_data['phone_number'], user_id
            ))
            
            if user_data['role'] == 'student' and student_data:
                student_query = """
                    UPDATE STUDENT SET first_name = %s, last_name = %s, 
                    student_num = %s, gender = %s, course = %s, department = %s WHERE user_id = %s
                """
                cursor.execute(student_query, (
                    student_data['first_name'], student_data['last_name'],
                    student_data['student_num'], student_data['gender'],
                    student_data.get('course'), student_data.get('department'),
                    user_id
                ))
            
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def delete_account(self, user_id):
        """Deletes a user account and associated student record."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("DELETE FROM STUDENT WHERE user_id = %s", (user_id,))
            
            cursor.execute("DELETE FROM USER WHERE user_id = %s", (user_id,))
            
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Delete Account Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_supplies(self):
        """Fetches all items from the INVENTORY_ITEM table."""
        if not self.connect():
            return []
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM INVENTORY_ITEM")
            return cursor.fetchall()
        except Error as e:
            print(f"Error fetching supplies: {e}")
            return []
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def add_product(self, product_data):
        """Adds a new product to the INVENTORY_ITEM table."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO INVENTORY_ITEM (name, category, quantity, description)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (
                product_data['name'], product_data['category'],
                product_data.get('quantity', 0),
                product_data.get('description', '')
            ))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Add Product Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_product(self, item_id, product_data):
        """Updates an existing product and triggers restock processing."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = """
                UPDATE INVENTORY_ITEM SET name = %s, category = %s, quantity = %s, description = %s
                WHERE item_id = %s
            """
            cursor.execute(query, (
                product_data['name'], product_data['category'],
                product_data.get('quantity', 0),
                product_data.get('description', ''), item_id
            ))
            self.connection.commit()
            
            self.process_restock(item_id)
            
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update Product Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def delete_product(self, item_id):
        """Deletes a product from the INVENTORY_ITEM table."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM INVENTORY_ITEM WHERE item_id = %s", (item_id,))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Delete Product Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def add_product_photo(self, item_id, photo_url, caption=""):
        """Adds a photo to a product in the ITEM_PHOTO table."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO ITEM_PHOTO (item_id, url, caption)
                VALUES (%s, %s, %s)
            """
            cursor.execute(query, (item_id, photo_url, caption))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Add Product Photo Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_product_photo(self, item_id):
        """Fetches the photo information for a product."""
        if not self.connect():
            return None
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = "SELECT photo_id, item_id, url, caption FROM ITEM_PHOTO WHERE item_id = %s"
            cursor.execute(query, (item_id,))
            return cursor.fetchone()
        except Error as e:
            print(f"Fetch Product Photo Error: {e}")
            return None
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_product_photo(self, item_id, photo_url, caption=""):
        """Updates the photo for a product."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            # Check if photo exists
            cursor.execute("SELECT photo_id FROM ITEM_PHOTO WHERE item_id = %s", (item_id,))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing photo
                query = "UPDATE ITEM_PHOTO SET url = %s, caption = %s WHERE item_id = %s"
                cursor.execute(query, (photo_url, caption, item_id))
            else:
                # Insert new photo
                query = "INSERT INTO ITEM_PHOTO (item_id, url, caption) VALUES (%s, %s, %s)"
                cursor.execute(query, (item_id, photo_url, caption))
            
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update Product Photo Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def delete_product_photo(self, item_id):
        """Deletes the photo for a product."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM ITEM_PHOTO WHERE item_id = %s", (item_id,))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Delete Product Photo Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def add_size_stock(self, item_id, size_data):
        """Adds size stock record for apparel items."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO INVENTORY_ITEM_SIZE (item_id, xs, s, m, l, xl, xxl)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                item_id, size_data.get('xs', 0), size_data.get('s', 0),
                size_data.get('m', 0), size_data.get('l', 0),
                size_data.get('xl', 0), size_data.get('xxl', 0)
            ))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Add Size Stock Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_size_stock(self, item_id):
        """Fetches the size stock for an apparel item."""
        if not self.connect():
            return None
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT size_item_id, item_id, xs, s, m, l, xl, xxl
                FROM INVENTORY_ITEM_SIZE WHERE item_id = %s
            """
            cursor.execute(query, (item_id,))
            return cursor.fetchone()
        except Error as e:
            print(f"Fetch Size Stock Error: {e}")
            return None
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_size_stock(self, item_id, size_data):
        """Updates the size stock and triggers restock processing."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT size_item_id FROM INVENTORY_ITEM_SIZE WHERE item_id = %s", (item_id,))
            existing = cursor.fetchone()
            
            if existing:
                query = """
                    UPDATE INVENTORY_ITEM_SIZE 
                    SET xs = %s, s = %s, m = %s, l = %s, xl = %s, xxl = %s
                    WHERE item_id = %s
                """
                cursor.execute(query, (
                    size_data.get('xs', 0), size_data.get('s', 0),
                    size_data.get('m', 0), size_data.get('l', 0),
                    size_data.get('xl', 0), size_data.get('xxl', 0), item_id
                ))
            else:
            
                query = """
                    INSERT INTO INVENTORY_ITEM_SIZE (item_id, xs, s, m, l, xl, xxl)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(query, (
                    item_id, size_data.get('xs', 0), size_data.get('s', 0),
                    size_data.get('m', 0), size_data.get('l', 0),
                    size_data.get('xl', 0), size_data.get('xxl', 0)
                ))
            
            self.connection.commit()
            
            self.process_restock(item_id)
            
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update Size Stock Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def delete_size_stock(self, item_id):
        """Deletes the size stock for an apparel item."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM INVENTORY_ITEM_SIZE WHERE item_id = %s", (item_id,))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Delete Size Stock Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_student_by_user_id(self, user_id):
        """Fetches student data (including gender, course, department) by user_id."""
        if not self.connect():
            return None
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = "SELECT student_id, first_name, last_name, student_num, gender, course, department FROM STUDENT WHERE user_id = %s"
            cursor.execute(query, (user_id,))
            return cursor.fetchone()
        except Error as e:
            print(f"Fetch Student Error: {e}")
            return None
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_notifications(self, user_id):
        """Fetches all notifications for a specific user."""
        if not self.connect():
            return []
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = "SELECT notif_id, message, type, is_read, created_time FROM NOTIFICATION WHERE user_id = %s ORDER BY created_time DESC"
            cursor.execute(query, (user_id,))
            return cursor.fetchall()
        except Error as e:
            print(f"Fetch Notifications Error: {e}")
            return []
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_supply_requests(self, student_id):
        """Fetches all supply requests for a specific student."""
        if not self.connect():
            return []
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT sr.request_id, sr.item_id, sr.quantity_requested, sr.size_requested, sr.status, sr.notes, sr.requested_date, sr.resolved_date,
                       ii.name, ii.category
                FROM SUPPLY_REQUEST sr
                JOIN INVENTORY_ITEM ii ON sr.item_id = ii.item_id
                WHERE sr.student_id = %s
                ORDER BY sr.requested_date DESC
            """
            cursor.execute(query, (student_id,))
            return cursor.fetchall()
        except Error as e:
            print(f"Fetch Supply Requests Error: {e}")
            return []
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def create_supply_request(self, student_id, item_id, quantity, size=None, notes=""):
        """Creates a new supply request with auto-stock checking."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            
            has_stock = False
            if size:
                cursor.execute(f"SELECT {size.lower()} FROM INVENTORY_ITEM_SIZE WHERE item_id = %s", (item_id,))
                size_stock = cursor.fetchone()
                if size_stock and size_stock[0] >= quantity:
                    has_stock = True
            else:
                cursor.execute("SELECT quantity FROM INVENTORY_ITEM WHERE item_id = %s", (item_id,))
                gen_stock = cursor.fetchone()
                if gen_stock and gen_stock[0] >= quantity:
                    has_stock = True

            status = 'Pending' if has_stock else 'Waiting Stock'

            query = """
                INSERT INTO SUPPLY_REQUEST (student_id, item_id, quantity_requested, size_requested, status, notes, requested_date)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
            """
            cursor.execute(query, (student_id, item_id, quantity, size, status, notes))
            request_id = cursor.lastrowid
            self.connection.commit()
            
            cursor.execute("SELECT user_id FROM STUDENT WHERE student_id = %s", (student_id,))
            student_user = cursor.fetchone()
            if student_user:
                cursor.execute("SELECT name FROM INVENTORY_ITEM WHERE item_id = %s", (item_id,))
                item = cursor.fetchone()
                item_name = item[0] if item else f"Item ID {item_id}"
                
                if has_stock:
                    message = f"Your request for {item_name} (ID: {request_id}) was submitted successfully."
                else:
                    message = f"Your request for {item_name} (ID: {request_id}) was submitted but is currently OUT OF STOCK. Please wait for it to restock."
                self.send_notification(student_user[0], message, "Request Submitted")

            return True
        except Error as e:
            self.connection.rollback()
            print(f"Create Supply Request Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def mark_notification_read(self, notif_id):
        """Marks a notification as read."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            cursor.execute("UPDATE NOTIFICATION SET is_read = 1 WHERE notif_id = %s", (notif_id,))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Mark Notification Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def mark_notification_unread(self, notif_id):
        """Marks a notification as unread."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            cursor.execute("UPDATE NOTIFICATION SET is_read = 0 WHERE notif_id = %s", (notif_id,))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Mark Notification Unread Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_user_by_username(self, username):
        """Fetches user by username to check if it exists."""
        if not self.connect():
            return None
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = "SELECT user_id FROM USER WHERE username = %s"
            cursor.execute(query, (username,))
            return cursor.fetchone()
        except Error as e:
            print(f"Fetch User by Username Error: {e}")
            return None
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def create_user(self, username, email, password, phone_number, role="student"):
        """Creates a new user account with status 'pending'."""
        if not self.connect():
            return None
            
        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO USER (username, email, password, phone_number, role, status)
                VALUES (%s, %s, %s, %s, %s, 'pending')
            """
            cursor.execute(query, (username, email, password, phone_number, role))
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            self.connection.rollback()
            print(f"Create User Error: {e}")
            return None
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def create_student(self, user_id, first_name, last_name, student_num, gender, course=None, department=None):
        """Creates a new student record."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO STUDENT (user_id, first_name, last_name, student_num, gender, course, department)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (user_id, first_name, last_name, student_num, gender, course, department))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Create Student Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_all_users(self):
        """Fetches all users with their student data (if applicable)."""
        if not self.connect():
            return []
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT u.user_id, u.username, u.email, u.phone_number, u.role, u.status,
                       s.student_id, s.first_name, s.last_name, s.student_num, s.gender, s.course, s.department
                FROM USER u
                LEFT JOIN STUDENT s ON u.user_id = s.user_id
                ORDER BY u.user_id DESC
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Error as e:
            print(f"Fetch All Users Error: {e}")
            return []
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_user_status(self, user_id, status):
        """Updates user account status (pending, verified, disabled)."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = "UPDATE USER SET status = %s WHERE user_id = %s"
            cursor.execute(query, (status, user_id))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update User Status Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_user_info(self, user_id, email=None, phone_number=None):
        """Updates user account information."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            updates = []
            values = []
            
            if email is not None:
                updates.append("email = %s")
                values.append(email)
            if phone_number is not None:
                updates.append("phone_number = %s")
                values.append(phone_number)
            
            if not updates:
                return True
            
            values.append(user_id)
            query = f"UPDATE USER SET {', '.join(updates)} WHERE user_id = %s"
            cursor.execute(query, values)
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update User Info Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_student_info(self, student_id, first_name=None, last_name=None, gender=None, course=None, department=None, student_num=None):
        """Updates student information."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            updates = []
            values = []
            
            if first_name is not None:
                updates.append("first_name = %s")
                values.append(first_name)
            if last_name is not None:
                updates.append("last_name = %s")
                values.append(last_name)
            if gender is not None:
                updates.append("gender = %s")
                values.append(gender)
            if student_num is not None:
                updates.append("student_num = %s")
                values.append(student_num)
            if course is not None:
                updates.append("course = %s")
                values.append(course)
            if department is not None:
                updates.append("department = %s")
                values.append(department)
            
            if not updates:
                return True
            
            values.append(student_id)
            query = f"UPDATE STUDENT SET {', '.join(updates)} WHERE student_id = %s"
            cursor.execute(query, values)
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update Student Info Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def create_distribution(self, request_id, student_id, item_id, quantity_given, mop, reference_no, payment_amount, receiver, img1, img2):
        if not self.connect(): return False
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT size_requested, status FROM SUPPLY_REQUEST WHERE request_id = %s", (request_id,))
            req = cursor.fetchone()
            if not req or req['status'] == 'Completed': return False

            size = req['size_requested']

            query = """
                INSERT INTO DISTRIBUTION (request_id, student_id, item_id, quantity_given, size, distributed_time, 
                                          mop, reference_no, payment_amount, receiver, image_attachment1, image_attachment2)
                VALUES (%s, %s, %s, %s, %s, NOW(), %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (request_id, student_id, item_id, quantity_given, size, mop, reference_no, payment_amount, receiver, img1, img2))
            
            # Reduce inventory
            if size:
                cursor.execute(f"UPDATE INVENTORY_ITEM_SIZE SET {size.lower()} = {size.lower()} - %s WHERE item_id = %s", (quantity_given, item_id))
            else:
                cursor.execute("UPDATE INVENTORY_ITEM SET quantity = quantity - %s WHERE item_id = %s", (quantity_given, item_id))

            cursor.execute("UPDATE SUPPLY_REQUEST SET status = 'Completed', resolved_date = NOW() WHERE request_id = %s", (request_id,))
            self.connection.commit()
            
            cursor.execute("SELECT user_id FROM STUDENT WHERE student_id = %s", (student_id,))
            student_user = cursor.fetchone()
            if student_user:
                self.send_notification(student_user['user_id'], f"Your request (ID: {request_id}) has been distributed.", "Distribution Successful")
            
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Create Distribution Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_distributions(self, student_id=None, archived=False):
        """Fetches distributions. Filters by student if provided, and by archive status."""
        if not self.connect():
            return []
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            archive_status = 1 if archived else 0
            
            if student_id:
                query = """
                    SELECT d.distribution_id, d.request_id, d.student_id, d.item_id, d.quantity_given, d.size, d.distributed_time, d.is_archived, d.distribution_id, d.mop, d.reference_no, d.payment_amount, d.receiver,
                           ii.name, ii.category, s.first_name, s.last_name, s.student_num, s.department, s.course
                    FROM DISTRIBUTION d
                    JOIN INVENTORY_ITEM ii ON d.item_id = ii.item_id
                    JOIN STUDENT s ON d.student_id = s.student_id
                    WHERE d.student_id = %s AND d.is_archived = %s
                    ORDER BY d.distributed_time DESC
                """
                cursor.execute(query, (student_id, archive_status))
            else:
                query = """
                    SELECT d.distribution_id, d.request_id, d.student_id, d.item_id, d.quantity_given, d.size, d.distributed_time, d.is_archived, d.distribution_id, d.mop, d.reference_no, d.payment_amount, d.receiver,
                           ii.name, ii.category, s.first_name, s.last_name, s.student_num, s.department, s.course
                    FROM DISTRIBUTION d
                    JOIN INVENTORY_ITEM ii ON d.item_id = ii.item_id
                    JOIN STUDENT s ON d.student_id = s.student_id
                    WHERE d.is_archived = %s
                    ORDER BY d.distributed_time DESC
                """
                cursor.execute(query, (archive_status,))
            return cursor.fetchall()
        except Error as e:
            print(f"Fetch Distributions Error: {e}")
            return []
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()
    def archive_distribution(self, dist_id):
        """Moves a distribution record to the archive."""
        if not self.connect(): return False
        try:
            cursor = self.connection.cursor()
            cursor.execute("UPDATE DISTRIBUTION SET is_archived = TRUE WHERE distribution_id = %s", (dist_id,))
            self.connection.commit()
            return True
        except Error as e:
            print(f"Archive Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def restore_distribution(self, dist_id):
        """Restores an archived distribution record back to history."""
        if not self.connect(): return False
        try:
            cursor = self.connection.cursor()
            cursor.execute("UPDATE DISTRIBUTION SET is_archived = FALSE WHERE distribution_id = %s", (dist_id,))
            self.connection.commit()
            return True
        except Error as e:
            print(f"Restore Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()            

    def update_distribution(self, dist_id, quantity, size=None):
        """Updates a distribution record."""
        if not self.connect():
            return False
        try:
            cursor = self.connection.cursor()
            query = "UPDATE DISTRIBUTION SET quantity_given = %s, size = %s WHERE distribution_id = %s"
            cursor.execute(query, (quantity, size, dist_id))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update Distribution Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def delete_distribution(self, dist_id):
        """Deletes a distribution record."""
        if not self.connect():
            return False
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM DISTRIBUTION WHERE distribution_id = %s", (dist_id,))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Delete Distribution Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def update_supply_request_status(self, request_id, status):
        """Updates the status of a supply request."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = "UPDATE SUPPLY_REQUEST SET status = %s WHERE request_id = %s"
            cursor.execute(query, (status, request_id))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Update Supply Request Status Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def fetch_all_supply_requests(self):
        """Fetches all supply requests (for admin view)."""
        if not self.connect():
            return []
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT sr.request_id, sr.quantity_requested, sr.size_requested, sr.status, sr.notes, sr.requested_date, sr.resolved_date,
                       ii.name, ii.category, ii.item_id,
                       s.student_id, s.first_name, s.last_name, s.student_num, s.user_id, s.department, s.course
                FROM SUPPLY_REQUEST sr
                JOIN INVENTORY_ITEM ii ON sr.item_id = ii.item_id
                JOIN STUDENT s ON sr.student_id = s.student_id
                ORDER BY sr.requested_date DESC
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Error as e:
            print(f"Fetch All Supply Requests Error: {e}")
            return []
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def send_notification(self, user_id, message, notif_type="General"):
        """Sends a notification to a specific user."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO NOTIFICATION (user_id, message, type, is_read, created_time)
                VALUES (%s, %s, %s, FALSE, NOW())
            """
            cursor.execute(query, (user_id, message, notif_type))
            self.connection.commit()
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Send Notification Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def edit_supply_request(self, request_id, quantity, size=None, notes=None):
        """Allows admin to modify a supply request."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            updates = []
            values = []
            
            if quantity is not None:
                updates.append("quantity_requested = %s")
                values.append(quantity)
            if size is not None:
                updates.append("size_requested = %s")
                values.append(size)
            if notes is not None:
                updates.append("notes = %s")
                values.append(notes)
                
            if not updates:
                return True
                
            values.append(request_id)
            query = f"UPDATE SUPPLY_REQUEST SET {', '.join(updates)} WHERE request_id = %s"
            cursor.execute(query, values)
            self.connection.commit()
            
            # Notify student
            cursor.execute("""
                SELECT s.user_id, ii.name 
                FROM SUPPLY_REQUEST sr
                JOIN STUDENT s ON sr.student_id = s.student_id
                JOIN INVENTORY_ITEM ii ON sr.item_id = ii.item_id
                WHERE sr.request_id = %s
            """, (request_id,))
            student = cursor.fetchone()
            if student:
                message = f"Your request for {student['name']} (ID: {request_id}) has been updated by an administrator."
                self.send_notification(student['user_id'], message, "Request Updated")
            
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Edit Supply Request Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def cancel_supply_request(self, request_id, reason):
        """Allows admin to cancel a supply request with a reason."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT s.user_id, ii.name 
                FROM SUPPLY_REQUEST sr
                JOIN STUDENT s ON sr.student_id = s.student_id
                JOIN INVENTORY_ITEM ii ON sr.item_id = ii.item_id
                WHERE sr.request_id = %s
            """, (request_id,))
            student = cursor.fetchone()

            query = """
                UPDATE SUPPLY_REQUEST 
                SET status = 'Cancelled', resolved_date = NOW(), cancellation_reason = %s
                WHERE request_id = %s
            """
            cursor.execute(query, (reason, request_id))
            self.connection.commit()
            
            if student:
                message = f"Your request for {student['name']} (ID: {request_id}) was cancelled. Reason: {reason}"
                self.send_notification(student['user_id'], message, "Request Cancelled")
                
            return True
        except Error as e:
            self.connection.rollback()
            print(f"Cancel Supply Request Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def approve_supply_request(self, request_id):
        """Approves a supply request if stock is available, else sets to 'Waiting Stock'."""
        if not self.connect():
            return False, "Database error"
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT sr.item_id, sr.quantity_requested, sr.size_requested, s.user_id, ii.name
                FROM SUPPLY_REQUEST sr
                JOIN STUDENT s ON sr.student_id = s.student_id
                JOIN INVENTORY_ITEM ii ON sr.item_id = ii.item_id
                WHERE sr.request_id = %s
            """, (request_id,))
            req = cursor.fetchone()
            
            if not req: return False, "Request not found"
                
            item_id = req['item_id']
            quantity_requested = req['quantity_requested']
            size = req['size_requested']
            user_id = req['user_id']
            item_name = req['name']
            
            has_stock = False
            if size:
                cursor.execute(f"SELECT {size.lower()} FROM INVENTORY_ITEM_SIZE WHERE item_id = %s", (item_id,))
                size_stock = cursor.fetchone()
                if size_stock and size_stock[size.lower()] >= quantity_requested:
                    has_stock = True
            else:
                cursor.execute("SELECT quantity FROM INVENTORY_ITEM WHERE item_id = %s", (item_id,))
                gen_stock = cursor.fetchone()
                if gen_stock and gen_stock['quantity'] >= quantity_requested:
                    has_stock = True
            
            if has_stock:
                status = 'Approved'
                message = f"Your request for {item_name} (ID: {request_id}) has been approved and is awaiting distribution."
            else:
                status = 'Waiting Stock'
                message = f"Your request for {item_name} (ID: {request_id}) was approved but is currently OUT OF STOCK. Please wait until it is restocked."
            
            cursor.execute("UPDATE SUPPLY_REQUEST SET status = %s WHERE request_id = %s", (status, request_id))
            self.connection.commit()
            
            self.send_notification(user_id, message, f"Request {status}")
            return True, status
        except Error as e:
            self.connection.rollback()
            print(f"Approve Error: {e}")
            return False, str(e)
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def process_restock(self, item_id):
        """Checks 'Waiting Stock' requests for an item and approves them if stock is now available."""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT request_id FROM SUPPLY_REQUEST 
                WHERE item_id = %s AND status = 'Waiting Stock'
                ORDER BY requested_date ASC
            """, (item_id,))
            waiting_requests = cursor.fetchall()
            
            for req in waiting_requests:
                self.approve_supply_request(req['request_id'])
            
            return True
        except Error as e:
            print(f"Process Restock Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()

    def delete_notification(self, notif_id):
        """Deletes a specific notification."""
        if not self.connect(): return False
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM NOTIFICATION WHERE notif_id = %s", (notif_id,))
            self.connection.commit()
            return True
        except Error as e:
            print(f"Delete Notification Error: {e}")
            return False
        finally:
            if self.connection.is_connected():
                cursor.close()
                self.connection.close()