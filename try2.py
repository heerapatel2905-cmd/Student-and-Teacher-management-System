import os
import sqlite3
from datetime import datetime
from tkinter import *
from PIL import ImageTk, Image
from tkinter import messagebox, simpledialog, filedialog
from tkinter.ttk import Combobox, Separator
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer, Image as ReportLabImage, Paragraph, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import shutil

# Constants
IMAGES_DIR = "images"
DB_FILE = "database.db"

# Create images directory if it doesn't exist
if not os.path.exists(IMAGES_DIR):
    os.makedirs(IMAGES_DIR)

class DatabaseManager:
    @staticmethod
    def get_connection():
        return sqlite3.connect(DB_FILE)
    
    @staticmethod
    def setup_database():
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()

        tables = [
            """CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_no TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                photo_path TEXT,
                dob TEXT,
                address TEXT,
                contact TEXT
            )""",
            """CREATE TABLE IF NOT EXISTS teachers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                code TEXT UNIQUE NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL,
                UNIQUE(roll_no, date)
            )""",
            """CREATE TABLE IF NOT EXISTS marks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT NOT NULL,
                subject_code TEXT NOT NULL,
                marks INTEGER NOT NULL,
                FOREIGN KEY (subject_code) REFERENCES subjects(code)
            )"""
        ]

        for table in tables:
            cursor.execute(table)

        # Add default data if needed
        cursor.execute("SELECT COUNT(*) FROM teachers")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO teachers (name, username, password) VALUES (?, ?, ?)",
                          ("Admin Teacher", "admin", "admin123"))
        
        cursor.execute("SELECT COUNT(*) FROM subjects")
        if cursor.fetchone()[0] == 0:
            default_subjects = [
                ("Mathematics", "MATH101"),
                ("Physics", "PHY101"),
                ("Chemistry", "CHE101"),
                ("Biology", "BIO101"),
                ("Computer Science", "CS101"),
                ("English", "ENG101"),
                ("History", "HIS101"),
                ("Geography", "GEO101"),
                ("Economics", "ECO101")
            ]
            cursor.executemany("INSERT INTO subjects (name, code) VALUES (?, ?)", default_subjects)
        
        conn.commit()
        conn.close()

    @staticmethod
    def get_student_by_roll_no(roll_no):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE roll_no=?", (roll_no,))
        student = cursor.fetchone()
        conn.close()
        
        if student:
            return {
                'id': student[0],
                'name': student[1],
                'roll_no': student[2],
                'password': student[3],
                'photo_path': student[4],
                'dob': student[5],
                'address': student[6],
                'contact': student[7]
            }
        return None

    @staticmethod
    def get_teacher_by_username(username):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM teachers WHERE username=?", (username,))
        teacher = cursor.fetchone()
        conn.close()
        
        if teacher:
            return {
                'id': teacher[0],
                'name': teacher[1],
                'username': teacher[2],
                'password': teacher[3]
            }
        return None

    @staticmethod
    def get_all_students():
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT roll_no, name FROM students ORDER BY name")
        students = cursor.fetchall()
        conn.close()
        return students

    @staticmethod
    def get_all_subjects():
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, code FROM subjects ORDER BY name")
        subjects = cursor.fetchall()
        conn.close()
        return subjects

    @staticmethod
    def get_todays_attendance(date):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT roll_no, status FROM attendance WHERE date=?", (date,))
        attendance = dict(cursor.fetchall())
        conn.close()
        return attendance

    @staticmethod
    def get_attendance_records(roll_no):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT date, status FROM attendance WHERE roll_no=?", (roll_no,))
        records = cursor.fetchall()
        conn.close()
        return records

    @staticmethod
    def get_marks_records(roll_no):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.name, m.marks 
            FROM marks m 
            JOIN subjects s ON m.subject_code = s.code 
            WHERE m.roll_no=?
            ORDER BY s.name
        """, (roll_no,))
        records = cursor.fetchall()
        conn.close()
        return records

    @staticmethod
    def add_or_update_marks(roll_no, subject_code, marks):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT marks FROM marks WHERE roll_no=? AND subject_code=?", (roll_no, subject_code))
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute("UPDATE marks SET marks=? WHERE roll_no=? AND subject_code=?", (marks, roll_no, subject_code))
        else:
            cursor.execute("INSERT INTO marks (roll_no, subject_code, marks) VALUES (?, ?, ?)", (roll_no, subject_code, marks))
        
        conn.commit()
        conn.close()

    @staticmethod
    def add_subject(name, code):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO subjects (name, code) VALUES (?, ?)", (name, code))
        conn.commit()
        conn.close()

    @staticmethod
    def delete_subject(code):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM marks WHERE subject_code=?", (code,))
        cursor.execute("DELETE FROM subjects WHERE code=?", (code,))
        conn.commit()
        conn.close()

    @staticmethod
    def get_student_data(roll_no):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, roll_no, dob, address, contact, photo_path FROM students WHERE roll_no=?", (roll_no,))
        student = cursor.fetchone()
        conn.close()
        
        if student:
            return {
                'name': student[0],
                'roll_no': student[1],
                'dob': student[2],
                'address': student[3],
                'contact': student[4],
                'photo_path': student[5]
            }
        return None

    @staticmethod
    def get_marks_data(roll_no):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.name, m.marks 
            FROM marks m 
            JOIN subjects s ON m.subject_code = s.code 
            WHERE m.roll_no=?
            ORDER BY s.name
        """, (roll_no,))
        marks = cursor.fetchall()
        conn.close()
        return marks

    @staticmethod
    def get_attendance_data(roll_no):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM attendance WHERE roll_no=? AND status='present'", (roll_no,))
        total_present = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM attendance WHERE roll_no=?", (roll_no,))
        total_attendance = cursor.fetchone()[0]
        conn.close()
        return {'present': total_present, 'total': total_attendance}

class FileManager:
    @staticmethod
    def copy_image_to_images_folder(source_path):
        if not source_path:
            return None
            
        try:
            filename = os.path.basename(source_path)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_filename = f"{timestamp}_{filename}"
            dest_path = os.path.join(IMAGES_DIR, new_filename)
            
            shutil.copy2(source_path, dest_path)
            return dest_path
        except Exception as e:
            print(f"Error copying image: {e}")
            return None

class PDFGenerator:
    @staticmethod
    def generate_marksheet_pdf(roll_no):
        try:
            student_data = DatabaseManager.get_student_data(roll_no)
            if not student_data:
                messagebox.showerror("Error", "Student not found!")
                return

            marks_data = DatabaseManager.get_marks_data(roll_no)
            if not marks_data:
                messagebox.showerror("Error", "No marks found for this student!")
                return

            attendance_data = DatabaseManager.get_attendance_data(roll_no)
            total_present = attendance_data['present']
            total_attendance = attendance_data['total']

            total_marks = sum(mark for _, mark in marks_data)
            max_marks = len(marks_data) * 100
            percentage = round((total_marks / max_marks) * 100, 2) if max_marks > 0 else 0
            grade = PDFGenerator.calculate_grade(percentage)

            pdf_file = f"Marksheet_{student_data['name'].replace(' ', '_')}.pdf"
            doc = SimpleDocTemplate(pdf_file, pagesize=letter)
            elements = []

            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(name="Title", parent=styles["Normal"], fontSize=18, alignment=1, spaceAfter=12, bold=True)
            address_style = ParagraphStyle(name="Address", parent=styles["Normal"], fontSize=12, alignment=1, spaceAfter=8)
            normal_style = styles["Normal"]

            # Add university header
            PDFGenerator.add_university_header(elements, title_style, address_style)
            
            # Add student details
            PDFGenerator.add_student_details(elements, student_data, normal_style)
            
            # Add marks table
            PDFGenerator.add_marks_table(elements, marks_data, total_marks, max_marks, percentage, total_present, total_attendance, grade)
            
            # Add signature section
            PDFGenerator.add_signature_section(elements)

            doc.build(elements)
            
            # Show success message and open PDF
            pdf_path = os.path.abspath(pdf_file)
            messagebox.showinfo("Success", f"Marksheet generated: {pdf_file}")
            
            try:
                os.startfile(pdf_path)
            except Exception as e:
                messagebox.showwarning("Warning", f"Could not open PDF automatically: {str(e)}\nPlease open the file manually at: {pdf_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate marksheet: {str(e)}")

    @staticmethod
    def calculate_grade(percentage):
        if percentage >= 90: return "A"
        elif percentage >= 80: return "A"
        elif percentage >= 70: return "B"
        elif percentage >= 60: return "C"
        else: return "D"

    @staticmethod
    def add_university_header(elements, title_style, address_style):
        university_name = Paragraph("<b>LJ UNIVERSITY</b>", title_style)
        university_address = Paragraph("Near Sanand-Sarkhej Circle, S.G. Road, Ahmedabad-382210", address_style)
        
        try:
            logo_path = os.path.join(IMAGES_DIR, "logo.jpg")
            if os.path.exists(logo_path):
                logo = ReportLabImage(logo_path, width=100, height=100)
                header_data = [[logo, university_name]]
                header_table = Table(header_data, colWidths=[100, 400])
                header_table.setStyle(TableStyle([
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ]))
                elements.append(header_table)
                elements.append(university_address)
                return
        except:
            pass
            
        elements.append(university_name)
        elements.append(university_address)
        elements.append(HRFlowable(width="100%", thickness=1.5, lineCap="round", color=colors.black, spaceBefore=5, spaceAfter=10))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("<b>OFFICIAL MARKSHEET</b>", title_style))
        elements.append(Spacer(1, 15))

    @staticmethod
    def add_student_details(elements, student_data, normal_style):
        try:
            if student_data['photo_path'] and os.path.exists(student_data['photo_path']):
                student_photo = ReportLabImage(student_data['photo_path'], width=80, height=80)
            else:
                student_photo = Paragraph("No Photo Available", normal_style)
        except:
            student_photo = Paragraph("No Photo Available", normal_style)

        student_details = f"""<b>Name:</b> {student_data['name']}<br/>
                            <b>Roll No:</b> {student_data['roll_no']}<br/>
                            <b>DOB:</b> {student_data['dob']}<br/>
                            <b>Address:</b> {student_data['address']}<br/>
                            <b>Contact:</b> {student_data['contact']}"""

        student_details_data = [[student_photo, Paragraph(student_details, normal_style)]]
        student_details_table = Table(student_details_data, colWidths=[100, 400])
        student_details_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("BOX", (0, 0), (-1, -1), 1, colors.black),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        elements.append(student_details_table)
        elements.append(Spacer(1, 15))

    @staticmethod
    def add_marks_table(elements, marks_data, total_marks, max_marks, percentage, total_present, total_attendance, grade):
        marks_table_data = [["Subject", "Marks", "Total Marks (Out of 100)"]]
        for subject, mark in marks_data:
            marks_table_data.append([subject, mark, "100"])
        
        marks_table_data += [
            ["Total Marks", total_marks, f"{max_marks}"],
            ["Percentage", f"{percentage}%", ""],
            ["Total Attendance", f"{total_present}/{total_attendance}", ""],
            ["Grade", grade, ""]
        ]

        marks_table = Table(marks_table_data, colWidths=[200, 100, 150])
        marks_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 1.2, colors.black),
            ("BOX", (0, 0), (-1, -1), 1.5, colors.black),
            ("SPAN", (1, -3), (2, -3)),
            ("SPAN", (1, -2), (2, -2)),
            ("SPAN", (1, -1), (2, -1)),
        ]))
        elements.append(marks_table)
        elements.append(Spacer(1, 30))

    @staticmethod
    def add_signature_section(elements):
        styles = getSampleStyleSheet()
        
        # Add space before signature section
        elements.append(Spacer(1, 40))
        
        # Create signature table data
        signature_data = []
        
        # Try to add signature image if available
        try:
            signature_path = os.path.join(IMAGES_DIR, "signature.png")
            if os.path.exists(signature_path):
                signature_img = ReportLabImage(signature_path, width=150, height=50)
                signature_data.append(["", signature_img, ""])
                
                # Add horizontal line below signature image
                line_cell = [""]  # Empty left cell
                line_cell.append(HRFlowable(width="60%", thickness=1, spaceBefore=5, spaceAfter=5,
                                        hAlign='CENTER', color=colors.black))
                line_cell.append("")  # Empty right cell
                signature_data.append(line_cell)
                
        except Exception as e:
            print(f"Error loading signature image: {e}")

        # Add Principal's Signature text
        signature_data.append(["", "Principal's Signature", ""])
        
        # Create the table
        signature_table = Table(signature_data, colWidths=[200, 200, 200])
        
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
            ('FONTSIZE', (1, -1), (1, -1), 12),
            ('FONTNAME', (1, -1), (1, -1), 'Helvetica-Bold'),
            # Special styling for the line row
            ('VALIGN', (1, 0), (1, 0), 'MIDDLE'),  # Line row
        ]))
        
        elements.append(signature_table)
        
class StudentManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("1200x800")
        
        # Theme configuration
        self.colors = {
            'primary': '#2c3e50',
            'accent': '#990000',
            'secondary': '#000066',
            'success': '#006633',
            'warning': '#f1c40f',
            'background': '#f0f8ff',
            'text': '#2c3e50',
            'white': '#ffffff'
        }
        
        self.root.configure(bg=self.colors['background'])
        self.root.minsize(1000, 600)
        
        # Image paths
        self.image_paths = {
            'logo': os.path.join(IMAGES_DIR, "logo.jpg"),
            'student_login': os.path.join(IMAGES_DIR, "studentlogin.jpg"),
            'teacher_login': os.path.join(IMAGES_DIR, "teacherlogin.jpg"),
            'student_dashboard': os.path.join(IMAGES_DIR, "stud1.jpeg"),
            'teacher_dashboard': os.path.join(IMAGES_DIR, "teach1.jpg"),
            'register': os.path.join(IMAGES_DIR, "reg1.jpg"),
            'signature': os.path.join(IMAGES_DIR, "signature.png"),
            'main_bg': os.path.join(IMAGES_DIR, "mainpage.jpg")
        }
        
        # Fonts
        self.title_font = ("Helvetica", 28, "bold")
        self.heading_font = ("Helvetica", 18, "bold")
        self.label_font = ("Helvetica", 14)
        self.button_font = ("Helvetica", 14, "bold")

        # Button styles
        self.button_styles = {
            'primary': {'bg': self.colors['secondary'], 'hover': self.colors['primary']},
            'success': {'bg': self.colors['success'], 'hover': '#27ae60'},
            'warning': {'bg': self.colors['warning'], 'hover': '#f39c12'},
            'accent': {'bg': self.colors['accent'], 'hover': '#c0392b'}
        }

        # Main Frame
        self.main_frame = Frame(root, bg=self.colors['background'], highlightthickness=0)
        self.main_frame.pack(fill=BOTH, expand=True)

        # Initialize UI
        self.load_logo()
        self.show_main_menu()

    def load_logo(self):
        try:
            if os.path.exists(self.image_paths['logo']):
                self.logo_image = Image.open(self.image_paths['logo'])
                self.logo_image = self.logo_image.resize((100, 100))
                self.logo_photo = ImageTk.PhotoImage(self.logo_image)
                self.logo_label = Label(
                    self.main_frame, 
                    image=self.logo_photo, 
                    bg=self.colors['background']
                )
                self.logo_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
            else:
                self.create_text_logo()
        except Exception as e:
            print(f"Error loading logo image: {e}")
            self.create_text_logo()

    def create_text_logo(self):
        self.logo_label = Label(
            self.main_frame, 
            text="🎓", 
            font=("Helvetica", 48),
            bg=self.colors['background'],
            fg=self.colors['primary']
        )
        self.logo_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        self.logo_photo = None

    def create_styled_button(self, parent, text, command, style='primary', width=25, **kwargs):
        button = Button(
            parent,
            text=text,
            command=command,
            width=width,
            font=self.button_font,
            bg=self.button_styles[style]['bg'],
            fg=self.colors['white'],
            relief=FLAT,
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            **kwargs
        )
        
        button.bind("<Enter>", lambda e: button.config(bg=self.button_styles[style]['hover']))
        button.bind("<Leave>", lambda e: button.config(bg=self.button_styles[style]['bg']))
        
        return button

    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def load_background_image(self, image_key):
        try:
            if os.path.exists(self.image_paths[image_key]):
                bg_image = Image.open(self.image_paths[image_key])
                # Get window dimensions
                window_width = self.root.winfo_width()
                window_height = self.root.winfo_height()
                # Resize image to window size
                bg_image = bg_image.resize((window_width, window_height), Image.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(bg_image)
                bg_label = Label(self.main_frame, image=self.bg_photo, highlightthickness=0)
                bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                bg_label.lower()
        except Exception as e:
            print(f"Error loading background image: {e}")

    def show_main_menu(self):
        self.clear_frame()
        self.load_background_image('main_bg')
        
        Label(
            self.main_frame,
            text="🎓 Student & Teacher Management System",
            font=self.title_font,
            bg=self.colors['background'],
            fg=self.colors['primary']
        ).grid(row=0, column=0, columnspan=2, pady=60)
        
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(1, weight=1)

        buttons = [
            ("Student Login", self.student_login, 'primary'),
            ("Teacher Login", self.teacher_login, 'success'),
            ("Exit", self.root.quit, 'accent')
        ]

        for i, (text, command, style) in enumerate(buttons, 1):
            self.create_styled_button(
                self.main_frame,
                text,
                command,
                style=style
            ).grid(row=i, column=0, columnspan=2, pady=15, padx=20)

    def student_login(self):
        self.clear_frame()
        self.load_background_image('student_login')

        self.login_label = Label(
            self.main_frame,
            text="Student Login",
            font=("Times New Roman", 50, "bold"),
            bg='#71C6E7',
            fg=self.colors['primary'],
            highlightthickness=0  # Remove label border if any
        )
        self.login_label.grid(row=2, column=0, columnspan=2, pady=(0, 50), sticky="w")

        # Roll Number Row
        Label(
            self.main_frame,
            text="Roll Number:",
            font=("Times New Roman", 20, "bold"),
            bg='#71C6E7',
            fg=self.colors['primary'],
            highlightthickness=0
        ).grid(row=4, column=0, pady=10, padx=(20, 5), sticky="w")

        self.roll_no_entry = Entry(
            self.main_frame,
            font=self.label_font,
            width=30,
            bg="white",
            highlightthickness=0,  # Remove entry border
            relief="flat"  # Remove 3D effect
        )
        self.roll_no_entry.grid(
            row=4,
            column=0,
            pady=5,
            padx=(200, 20),
            sticky="w"
        )

        # Password Row
        Label(
            self.main_frame,
            text="Password:",
            font=("Times New Roman", 20, "bold"),
            bg='#71C6E7',
            fg=self.colors['primary'],
            highlightthickness=0
        ).grid(row=5, column=0, pady=20, padx=(20, 5), sticky="w")

        self.password_entry = Entry(
            self.main_frame,
            font=self.label_font,
            width=30,
            show="*",
            bg="white",
            highlightthickness=0,  # Remove entry border
            relief="flat"
        )
        self.password_entry.grid(
            row=5,
            column=0,
            pady=5,
            padx=(200, 20),
            sticky="w"
        )

        # Buttons - left-aligned with the entry fields
        Button(
            self.main_frame,
            text="Login",
            command=self.student_auth,
            width=20,
            font=self.button_font,
            bg=self.colors['secondary'],
            fg=self.colors['white'],
            relief=FLAT,
            bd=0,
            padx=20,
            pady=20,
            activebackground=self.colors['success'],
            highlightthickness=0  # Remove button border
        ).grid(row=6, column=0, pady=(20, 10), padx=(200, 0), sticky="w")

        Button(
            self.main_frame,
            text="Back",
            command=self.show_main_menu,
            width=20,
            font=self.button_font,
            bg=self.colors['accent'],
            fg=self.colors['white'],
            relief=FLAT,
            bd=0,
            padx=20,
            pady=20,
            activebackground=self.colors['accent'],
            highlightthickness=0  # Remove button border
        ).grid(row=7, column=0, pady=10, padx=(200, 0), sticky="w")

    def teacher_login(self):
        self.clear_frame()
        self.load_background_image('teacher_login')

        Label(
            self.main_frame,
            text="Teacher Login",
            font=("Times New Roman", 50, "bold"),
            bg=self.colors['background'],
            fg=self.colors['primary']
        ).grid(row=0, column=0, columnspan=2, pady=20)

        Label(
            self.main_frame,
            text="Username:",
            font=("Times New Roman", 20, "bold"),
            bg=self.colors['background'],
            fg=self.colors['primary']
        ).grid(row=2, column=0, pady=20, sticky="e", padx=(10, 5))

        self.username_entry = Entry(
            self.main_frame,
            font=self.label_font,
            width=30
        )
        self.username_entry.grid(row=2, column=1, pady=10, padx=(0, 20), sticky="w")

        Label(
            self.main_frame,
            text="Password:",
            font=("Times New Roman", 20, "bold"),
            bg=self.colors['background'],
            fg=self.colors['primary']
        ).grid(row=3, column=0, pady=10, sticky="e", padx=(10, 5))

        self.password_entry = Entry(
            self.main_frame,
            font=self.label_font,
            width=30,
            show="*"
        )
        self.password_entry.grid(row=3, column=1, pady=10, padx=(0, 20), sticky="w")

        Button(
            self.main_frame,
            text="Login",
            command=self.teacher_auth,
            width=20,
            font=self.button_font,
            bg=self.colors['secondary'],
            fg=self.colors['white'],
            relief=FLAT,
            bd=0,
            padx=20,
            pady=10
        ).grid(row=5, column=0, columnspan=2, pady=20)

        Button(
            self.main_frame,
            text="Back",
            command=self.show_main_menu,
            width=20,
            font=self.button_font,
            bg=self.colors['accent'],
            fg=self.colors['white'],
            relief=FLAT,
            bd=0,
            padx=20,
            pady=10
        ).grid(row=6, column=0, columnspan=2, pady=10)

    def teacher_auth(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        if username and password:
            teacher = DatabaseManager.get_teacher_by_username(username)
            if teacher and password == teacher['password']:
                self.teacher_dashboard()
            else:
                messagebox.showerror("Error", "Invalid login credentials.")

    def student_auth(self):
        roll_no = self.roll_no_entry.get()
        password = self.password_entry.get()
        if roll_no and password:
            student = DatabaseManager.get_student_by_roll_no(roll_no)
            if student and password == student['password']:
                self.student_dashboard(roll_no)
            else:
                messagebox.showerror("Error", "Invalid login credentials.")

    def student_dashboard(self, roll_no):
        self.clear_frame()
        self.load_background_image('student_dashboard')
        
        student = DatabaseManager.get_student_by_roll_no(roll_no)
        if not student:
            messagebox.showerror("Error", "Student not found!")
            return

        # Header with photo and name
        header_frame = Frame(self.main_frame, bg=self.colors['background'])
        header_frame.grid(row=0, column=0, pady=20, padx=20, sticky="w")
        
        if student['photo_path'] and os.path.exists(student['photo_path']):
            try:
                photo = Image.open(student['photo_path'])
                photo = photo.resize((100, 100), Image.LANCZOS)
                photo = ImageTk.PhotoImage(photo)
                photo_label = Label(header_frame, image=photo, bg=self.colors['background'])
                photo_label.image = photo
                photo_label.pack(side=LEFT, padx=(0, 20))
            except Exception as e:
                print(f"Error loading photo: {e}")
        
        Label(
            header_frame,
            text=f"Welcome, {student['name']}",
            font=("Times New Roman", 50, "bold"),
            bg='white',
            fg=self.colors['primary']
        ).pack(side=LEFT)

        Label(
            self.main_frame,
            text=f"Roll No: {roll_no}",
            font=("Times New Roman", 30, "bold"),
            bg='white',
            fg='#43302E'
        ).grid(row=1, column=0, pady=(0, 30), padx=20, sticky="w")

        buttons = [
            ("View Attendance", lambda: self.view_attendance(roll_no), 'primary'),
            ("View Marks", lambda: self.view_marks(roll_no), 'success'),
            ("Download Marksheet", lambda: self.generate_marksheet(roll_no), 'warning'),
            ("Logout", self.show_main_menu, 'accent')
        ]

        for i, (text, command, style) in enumerate(buttons, 2):
            self.create_styled_button(
                self.main_frame,
                text,
                command,
                style=style
            ).grid(row=i, column=0, pady=15, padx=20, sticky="w")

    def teacher_dashboard(self):
        self.clear_frame()
        self.load_background_image('teacher_dashboard')
        
        Label(
            self.main_frame,
            text="Welcome, Teacher",
            font=("Times New Roman", 50, "bold"),
            bg=self.colors['background'],
            fg=self.colors['primary']
        ).grid(row=0, column=0, columnspan=2, pady=20)

        buttons = [
            ("Register Student", self.register_student, 'primary'),
            ("Mark Attendance", self.mark_attendance, 'success'),
            ("Add Marks", self.add_marks, 'warning'),
            ("Manage Subjects", self.manage_subjects, 'primary'),
            ("Generate Marksheet", self.generate_marksheet, 'success'),
            ("Logout", self.show_main_menu, 'accent')
        ]

        for i, (text, command, style) in enumerate(buttons, 1):
            self.create_styled_button(
                self.main_frame,
                text,
                command,
                style=style
            ).grid(row=i, column=0, pady=20, padx=20)

    def register_student(self):
        self.clear_frame()
        self.load_background_image('register')

        Label(
            self.main_frame,
            text="Register Student",
            font=("Times New Roman", 50, "bold"),
            bg='#033E3E',
            fg='white'
        ).grid(row=0, column=0, columnspan=2, pady=20)

        fields = [
            ("Name:", "name_entry"),
            ("Roll Number:", "roll_no_entry"),
            ("Password:", "password_entry", "*"),
            ("Date of Birth:", "dob_entry"),
            ("Address:", "address_entry"),
            ("Contact:", "contact_entry"),
            ("Photo:", "photo_entry")
        ]

        for i, (label_text, attr_name, *extra) in enumerate(fields, 1):
            Label(
                self.main_frame,
                text=label_text,
                font=("Times New Roman", 20, "bold"),
                bg='#033E3E',
                fg='white'
            ).grid(row=i, column=0, pady=10, sticky="e")

            if attr_name == "photo_entry":
                entry = Entry(self.main_frame, font=self.label_font, width=30)
                entry.grid(row=i, column=1, pady=10)
                Button(
                    self.main_frame,
                    text="Browse",
                    command=self.browse_photo,
                    width=10,
                    font=self.button_font,
                    bg=self.colors['secondary'],
                    fg=self.colors['white']
                ).grid(row=i, column=2, pady=10)
            else:
                entry = Entry(
                    self.main_frame,
                    font=self.label_font,
                    width=30,
                    show=extra[0] if extra else None
                )
                entry.grid(row=i, column=1, pady=10, padx=10)

            setattr(self, attr_name, entry)

        Button(
            self.main_frame,
            text="Register",
            command=self.register_student_db,
            width=20,
            font=self.button_font,
            bg=self.colors['success'],
            fg=self.colors['white']
        ).grid(row=len(fields)+1, column=0, columnspan=2, pady=20)

        Button(
            self.main_frame,
            text="Back",
            command=self.teacher_dashboard,
            width=20,
            font=self.button_font,
            bg=self.colors['accent'],
            fg=self.colors['white']
        ).grid(row=len(fields)+2, column=0, columnspan=2, pady=10)

    def browse_photo(self):
        filename = filedialog.askopenfilename(
            title="Select Photo",
            filetypes=(("Image Files", "*.jpg;*.jpeg;*.png;*.gif"),)
        )
        if filename:
            new_path = FileManager.copy_image_to_images_folder(filename)
            if new_path:
                self.photo_entry.delete(0, END)
                self.photo_entry.insert(0, new_path)
            else:
                messagebox.showerror("Error", "Failed to save image. Please try again.")

    def register_student_db(self):
        required_fields = [
            (self.name_entry, "name"),
            (self.roll_no_entry, "roll number"),
            (self.password_entry, "password"),
            (self.dob_entry, "date of birth"),
            (self.address_entry, "address"),
            (self.contact_entry, "contact")
        ]

        data = {}
        for field, name in required_fields:
            value = field.get().strip()
            if not value:
                messagebox.showerror("Error", f"Please enter {name}.")
                return
            data[name.replace(" ", "_")] = value

        photo_path = self.photo_entry.get()
        if photo_path:
            photo_path = os.path.relpath(photo_path)

        try:
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT INTO students (name, roll_no, password, photo_path, dob, address, contact) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (data['name'], data['roll_number'], data['password'], photo_path, data['date_of_birth'], data['address'], data['contact'])
            )
            
            conn.commit()
            messagebox.showinfo("Success", "Student registered successfully!")
            self.teacher_dashboard()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Roll number already exists.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to register student: {str(e)}")
        finally:
            conn.close()

    def mark_attendance(self):
        self.clear_frame()
        
        container = Frame(self.main_frame, bg=self.colors['background'])
        container.pack(fill=BOTH, expand=True, padx=40, pady=30)
        
        header = Frame(container, bg=self.colors['background'])
        header.pack(fill=X, pady=(0, 30))
        
        Button(
            header,
            text="← Back",
            command=self.teacher_dashboard,
            font=("Segoe UI", 12),
            bg=self.colors['background'],
            fg="#666666",
            bd=0
        ).pack(side=LEFT)
        
        Label(
            header,
            text="Mark Attendance",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['background'],
            fg="#2c3e50"
        ).pack(side=LEFT, padx=20)

        main_card = Frame(container, bg="white", relief="solid", bd=1)
        main_card.pack(fill=BOTH, expand=True)
        
        inner_frame = Frame(main_card, bg="white", padx=30, pady=30)
        inner_frame.pack(fill=BOTH, expand=True)
        
        date_frame = Frame(inner_frame, bg="white")
        date_frame.pack(fill=X, pady=(0, 20))
        
        Label(
            date_frame,
            text="Date:",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#2c3e50"
        ).pack(side=LEFT)
        
        today_date = datetime.today().strftime('%Y-%m-%d')
        Label(
            date_frame,
            text=today_date,
            font=("Segoe UI", 12),
            bg="white",
            fg="#2c3e50",
            padx=10
        ).pack(side=LEFT)
        
        table_container = Frame(inner_frame, bg="white")
        table_container.pack(fill=BOTH, expand=True)
        
        header_frame = Frame(table_container, bg="#3498db")
        header_frame.pack(fill=X)
        
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=2)
        header_frame.grid_columnconfigure(2, weight=1)
        header_frame.grid_columnconfigure(3, weight=1)
        
        Label(
            header_frame,
            text="Roll No",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            anchor="w"
        ).grid(row=0, column=0, sticky="ew")
        
        Label(
            header_frame,
            text="Student Name",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            anchor="w"
        ).grid(row=0, column=1, sticky="ew")
        
        Label(
            header_frame,
            text="Attendance",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            anchor="w"
        ).grid(row=0, column=2, columnspan=2, sticky="ew")
        
        canvas = Canvas(table_container, bg="white", highlightthickness=0)
        scrollbar = Scrollbar(table_container, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollable_frame.grid_columnconfigure(0, weight=1)
        scrollable_frame.grid_columnconfigure(1, weight=2)
        scrollable_frame.grid_columnconfigure(2, weight=1)
        scrollable_frame.grid_columnconfigure(3, weight=1)
        
        students = DatabaseManager.get_all_students()
        existing_attendance = DatabaseManager.get_todays_attendance(today_date)
        
        self.attendance_entries = {}
        self.attendance_buttons = {}
        
        for i, (roll_no, name) in enumerate(students):
            Label(
                scrollable_frame,
                text=roll_no,
                font=("Segoe UI", 12),
                bg="white",
                anchor="w",
                padx=20,
                pady=10
            ).grid(row=i, column=0, sticky="ew")
            
            Label(
                scrollable_frame,
                text=name,
                font=("Segoe UI", 12),
                bg="white",
                anchor="w",
                padx=20,
                pady=10
            ).grid(row=i, column=1, sticky="ew")
            
            status_var = StringVar()
            self.attendance_entries[roll_no] = status_var
            
            if roll_no in existing_attendance:
                status_var.set(existing_attendance[roll_no])
            
            present_btn = Button(
                scrollable_frame,
                text="Present",
                command=lambda r=roll_no: self.set_attendance(r, "present"),
                font=("Segoe UI", 11),
                bg="#2ecc71" if roll_no in existing_attendance and existing_attendance[roll_no] == "present" else "white",
                fg="white" if roll_no in existing_attendance and existing_attendance[roll_no] == "present" else "#2ecc71",
                relief="flat",
                padx=15,
                pady=5
            )
            present_btn.grid(row=i, column=2, padx=5, pady=5, sticky="ew")
            
            absent_btn = Button(
                scrollable_frame,
                text="Absent",
                command=lambda r=roll_no: self.set_attendance(r, "absent"),
                font=("Segoe UI", 11),
                bg="#e74c3c" if roll_no in existing_attendance and existing_attendance[roll_no] == "absent" else "white",
                fg="white" if roll_no in existing_attendance and existing_attendance[roll_no] == "absent" else "#e74c3c",
                relief="flat",
                padx=15,
                pady=5
            )
            absent_btn.grid(row=i, column=3, padx=5, pady=5, sticky="ew")
            
            self.attendance_buttons[roll_no] = {'present': present_btn, 'absent': absent_btn}
            
            if i < len(students) - 1:
                separator = Frame(scrollable_frame, height=1, bg="#e0e0e0")
                separator.grid(row=i+1, column=0, columnspan=4, sticky="ew", padx=20)
        
        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        button_frame = Frame(inner_frame, bg="white")
        button_frame.pack(fill=X, pady=(20, 0))
        
        Button(
            button_frame,
            text="Submit Attendance",
            command=self.submit_attendance,
            font=("Segoe UI", 12),
            bg="#2ecc71",
            fg="white",
            relief="flat",
            padx=30,
            pady=10
        ).pack()

    def set_attendance(self, roll_no, status):
        self.attendance_entries[roll_no].set(status)
        
        if roll_no in self.attendance_buttons:
            present_btn = self.attendance_buttons[roll_no]['present']
            absent_btn = self.attendance_buttons[roll_no]['absent']
            
            present_btn.configure(
                bg="#2ecc71" if status == "present" else "white",
                fg="white" if status == "present" else "#2ecc71"
            )
            
            absent_btn.configure(
                bg="#e74c3c" if status == "absent" else "white",
                fg="white" if status == "absent" else "#e74c3c"
            )

    def submit_attendance(self):
        today = datetime.today().strftime('%Y-%m-%d')
        conn = DatabaseManager.get_connection()
        if not conn:
            return
            
        try:
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            cursor.execute("DELETE FROM attendance WHERE date=?", (today,))
            
            for roll_no, status_var in self.attendance_entries.items():
                status = status_var.get().lower()
                if status in ["present", "absent"]:
                    cursor.execute(
                        "INSERT INTO attendance (roll_no, date, status) VALUES (?, ?, ?)",
                        (roll_no, today, status)
                    )
            
            conn.commit()
            messagebox.showinfo("Success", "Attendance marked successfully!")
            self.teacher_dashboard()
            
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to mark attendance: {str(e)}")
        finally:
            conn.close()

    def add_marks(self):
        self.clear_frame()
        
        container = Frame(self.main_frame, bg=self.colors['background'])
        container.pack(fill=BOTH, expand=True, padx=40, pady=30)
        
        header = Frame(container, bg=self.colors['background'])
        header.pack(fill=X, pady=(0, 30))
        
        Button(
            header,
            text="← Back",
            command=self.teacher_dashboard,
            font=("Segoe UI", 12),
            bg=self.colors['background'],
            fg="#666666",
            bd=0
        ).pack(side=LEFT)
        
        Label(
            header,
            text="Add Marks",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['background'],
            fg="#2c3e50"
        ).pack(side=LEFT, padx=20)

        main_card = Frame(container, bg="white", relief="solid", bd=1)
        main_card.pack(fill=BOTH, expand=True)
        
        inner_frame = Frame(main_card, bg="white", padx=30, pady=30)
        inner_frame.pack(fill=BOTH, expand=True)
        
        selection_frame = Frame(inner_frame, bg="white")
        selection_frame.pack(fill=X, pady=(0, 20))
        
        student_frame = Frame(selection_frame, bg="white")
        student_frame.pack(fill=X, pady=10)
        
        Label(
            student_frame,
            text="Select Student:",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#666666"
        ).pack(side=LEFT)
        
        students = DatabaseManager.get_all_students()
        self.student_var = StringVar()
        student_combo = Combobox(
            student_frame,
            textvariable=self.student_var,
            values=[f"{name} ({roll_no})" for roll_no, name in students],
            state="readonly",
            font=("Segoe UI", 11),
            width=40
        )
        student_combo.pack(side=LEFT, padx=20)
        
        subject_frame = Frame(selection_frame, bg="white")
        subject_frame.pack(fill=X, pady=10)
        
        Label(
            subject_frame,
            text="Select Subject:",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#666666"
        ).pack(side=LEFT)
        
        subjects = DatabaseManager.get_all_subjects()
        self.subject_var = StringVar()
        subject_combo = Combobox(
            subject_frame,
            textvariable=self.subject_var,
            values=[f"{name} ({code})" for name, code in subjects],
            state="readonly",
            font=("Segoe UI", 11),
            width=40
        )
        subject_combo.pack(side=LEFT, padx=20)
        
        marks_frame = Frame(selection_frame, bg="white")
        marks_frame.pack(fill=X, pady=10)
        
        Label(
            marks_frame,
            text="Enter Marks:",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#666666"
        ).pack(side=LEFT)
        
        self.marks_entry = Entry(
            marks_frame,
            font=("Segoe UI", 11),
            width=10,
            justify='center'
        )
        self.marks_entry.pack(side=LEFT, padx=20)
        
        Label(
            marks_frame,
            text="/ 100",
            font=("Segoe UI", 12),
            bg="white",
            fg="#2c3e50"
        ).pack(side=LEFT)
        
        vcmd = self.root.register(self.validate_marks)
        self.marks_entry.config(validate="key", validatecommand=(vcmd, '%P'))
        
        button_frame = Frame(inner_frame, bg="white")
        button_frame.pack(fill=X, pady=20)
        
        Button(
            button_frame,
            text="Add Marks",
            command=self.add_marks_db,
            font=("Segoe UI", 12),
            bg="#2ecc71",
            fg="white",
            relief="flat",
            padx=30,
            pady=10
        ).pack()

    def validate_marks(self, P):
        if P == "": return True
        try:
            value = int(P)
            return 0 <= value <= 100
        except ValueError:
            return False

    def add_marks_db(self):
        student = self.student_var.get()
        subject = self.subject_var.get()
        marks = self.marks_entry.get()
        
        if not student or not subject or not marks:
            messagebox.showerror("Error", "Please fill all fields.")
            return
            
        try:
            roll_no = student.split("(")[1].strip(")")
            subject_code = subject.split("(")[1].strip(")")
            marks = int(marks)
            
            if not (0 <= marks <= 100):
                messagebox.showerror("Error", "Marks must be between 0 and 100.")
                return
                
            DatabaseManager.add_or_update_marks(roll_no, subject_code, marks)
            messagebox.showinfo("Success", "Marks added successfully!")
            self.teacher_dashboard()
            
        except ValueError:
            messagebox.showerror("Error", "Invalid marks value.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add marks: {str(e)}")

    def generate_marksheet(self, student_roll_no=None):
        marksheet_window = Toplevel(self.root)
        marksheet_window.title("Generate Marksheet")
        marksheet_window.geometry("500x400")
        marksheet_window.configure(bg=self.colors['background'])
        marksheet_window.resizable(False, False)
        
        main_frame = Frame(marksheet_window, bg=self.colors['background'], padx=30, pady=30)
        main_frame.pack(fill=BOTH, expand=True)
        
        Label(
            main_frame,
            text="Generate Marksheet",
            font=("Helvetica", 24, "bold"),
            bg=self.colors['background'],
            fg=self.colors['primary']
        ).pack(pady=(0, 30))
        
        students = DatabaseManager.get_all_students()
        if not students:
            messagebox.showinfo("Info", "No students found in the database.")
            marksheet_window.destroy()
            return
        
        selection_frame = Frame(main_frame, bg=self.colors['background'])
        selection_frame.pack(fill=X, pady=20)
        
        Label(
            selection_frame,
            text="Select Student:",
            font=self.label_font,
            bg=self.colors['background'],
            fg=self.colors['primary']
        ).pack(side=LEFT, padx=(0, 10))
        
        student_var = StringVar()
        student_combo = Combobox(
            selection_frame,
            textvariable=student_var,
            values=[f"{name} ({roll_no})" for roll_no, name in students],
            state="readonly",
            width=40,
            font=self.label_font
        )
        student_combo.pack(side=LEFT, padx=10)
        
        if student_roll_no:
            for roll_no, name in students:
                if roll_no == student_roll_no:
                    student_var.set(f"{name} ({roll_no})")
                    student_combo.config(state="disabled")
                    break
        
        self.create_styled_button(
            main_frame,
            "Generate Marksheet",
            lambda: PDFGenerator.generate_marksheet_pdf(student_var.get().split("(")[1].strip(")")),
            style='success',
            width=20
        ).pack(pady=20)
        
        self.create_styled_button(
            main_frame,
            "Close",
            marksheet_window.destroy,
            style='accent',
            width=20
        ).pack(pady=10)
        
        marksheet_window.update_idletasks()
        width = marksheet_window.winfo_width()
        height = marksheet_window.winfo_height()
        x = (marksheet_window.winfo_screenwidth() // 2) - (width // 2)
        y = (marksheet_window.winfo_screenheight() // 2) - (height // 2)
        marksheet_window.geometry(f'{width}x{height}+{x}+{y}')
        
        marksheet_window.transient(self.root)
        marksheet_window.grab_set()
        self.root.wait_window(marksheet_window)

    def view_attendance(self, roll_no):
        records = DatabaseManager.get_attendance_records(roll_no)
        
        if records:
            attendance_window = Toplevel(self.root)
            attendance_window.title("Attendance Records")
            attendance_window.geometry("600x400")
            attendance_window.configure(bg=self.colors['background'])
            attendance_window.resizable(True, True)
            
            main_frame = Frame(attendance_window, bg=self.colors['background'], padx=20, pady=20)
            main_frame.pack(fill=BOTH, expand=True)
            
            header_frame = Frame(main_frame, bg=self.colors['background'])
            header_frame.pack(fill=X, pady=(0, 20))
            
            Label(
                header_frame,
                text="Attendance Records",
                font=("Helvetica", 20, "bold"),
                bg=self.colors['background'],
                fg=self.colors['primary']
            ).pack(side=LEFT)
            
            canvas = Canvas(main_frame, bg=self.colors['background'], highlightthickness=0)
            scrollbar = Scrollbar(main_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = Frame(canvas, bg=self.colors['background'])
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_reqwidth())
            canvas.configure(yscrollcommand=scrollbar.set)
            
            header_style = {"font": ("Helvetica", 12, "bold"), "bg": self.colors['secondary'], "fg": self.colors['white'], "padx": 10, "pady": 5}
            Label(scrollable_frame, text="Date", **header_style).grid(row=0, column=0, sticky="ew", padx=5, pady=5)
            Label(scrollable_frame, text="Status", **header_style).grid(row=0, column=1, sticky="ew", padx=5, pady=5)
            
            scrollable_frame.grid_columnconfigure(0, weight=1)
            scrollable_frame.grid_columnconfigure(1, weight=1)
            
            for i, (date, status) in enumerate(records, 1):
                row_style = {"font": ("Helvetica", 11), "bg": self.colors['background'], "padx": 10, "pady": 5}
                status_color = self.colors['success'] if status.lower() == "present" else self.colors['accent']
                
                Label(scrollable_frame, text=date, **row_style).grid(row=i, column=0, sticky="ew", padx=5, pady=2)
                Label(scrollable_frame, text=status, fg=status_color, **row_style).grid(row=i, column=1, sticky="ew", padx=5, pady=2)
            
            scrollbar.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)
        else:
            messagebox.showinfo("Info", "No attendance records found.")

    def view_marks(self, roll_no):
        records = DatabaseManager.get_marks_records(roll_no)
        
        if records:
            marks_window = Toplevel(self.root)
            marks_window.title("Marks Records")
            marks_window.geometry("600x400")
            marks_window.configure(bg=self.colors['background'])
            marks_window.resizable(True, True)
            
            main_frame = Frame(marks_window, bg=self.colors['background'], padx=20, pady=20)
            main_frame.pack(fill=BOTH, expand=True)
            
            header_frame = Frame(main_frame, bg=self.colors['background'])
            header_frame.pack(fill=X, pady=(0, 20))
            
            Label(
                header_frame,
                text="Marks Records",
                font=("Helvetica", 20, "bold"),
                bg=self.colors['background'],
                fg=self.colors['primary']
            ).pack(side=LEFT)
            
            canvas = Canvas(main_frame, bg=self.colors['background'], highlightthickness=0)
            scrollbar = Scrollbar(main_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = Frame(canvas, bg=self.colors['background'])
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_reqwidth())
            canvas.configure(yscrollcommand=scrollbar.set)
            
            scrollbar.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)
            
            header_style = {"font": ("Helvetica", 12, "bold"), "bg": self.colors['secondary'], "fg": self.colors['white'], "padx": 10, "pady": 5}
            Label(scrollable_frame, text="Subject", **header_style).grid(row=0, column=0, sticky="ew", padx=5, pady=5)
            Label(scrollable_frame, text="Marks", **header_style).grid(row=0, column=1, sticky="ew", padx=5, pady=5)
            
            scrollable_frame.grid_columnconfigure(0, weight=1)
            scrollable_frame.grid_columnconfigure(1, weight=1)
            
            for i, (subject, marks) in enumerate(records, 1):
                row_style = {"font": ("Helvetica", 11), "bg": self.colors['background'], "padx": 10, "pady": 5}
                Label(scrollable_frame, text=subject, **row_style).grid(row=i, column=0, sticky="ew", padx=5, pady=2)
                Label(scrollable_frame, text=str(marks), **row_style).grid(row=i, column=1, sticky="ew", padx=5, pady=2)
            
            total_marks = sum(marks for _, marks in records)
            max_marks = len(records) * 100
            percentage = round((total_marks / max_marks) * 100, 2)
            
            summary_frame = Frame(scrollable_frame, bg=self.colors['background'])
            summary_frame.grid(row=len(records) + 2, column=0, columnspan=2, sticky="ew", pady=20)
            
            summary_style = {"font": ("Helvetica", 12, "bold"), "bg": self.colors['background'], "padx": 10, "pady": 5}
            Label(summary_frame, text=f"Total Marks: {total_marks}/{max_marks}", **summary_style).pack()
            Label(summary_frame, text=f"Percentage: {percentage}%", **summary_style).pack()
            
            grade = "A+" if percentage >= 90 else "A" if percentage >= 80 else "B" if percentage >= 70 else "C" if percentage >= 60 else "D"
            Label(summary_frame, text=f"Grade: {grade}", **summary_style).pack()
        else:
            messagebox.showinfo("Info", "No marks records found.")

    def manage_subjects(self):
        self.clear_frame()
        
        header_frame = Frame(self.main_frame, bg=self.colors['background'])
        header_frame.pack(fill=X, pady=(20,30), padx=20)
        
        Button(
            header_frame,
            text="← Back",
            command=self.teacher_dashboard,
            font=("Segoe UI", 12),
            bg=self.colors['background'],
            fg="#666666",
            bd=0
        ).pack(side=LEFT)
        
        Label(
            header_frame,
            text="Manage Subjects",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['background'],
            fg="#2c3e50"
        ).pack(side=LEFT, padx=20)

        panels_frame = Frame(self.main_frame, bg=self.colors['background'])
        panels_frame.pack(fill=BOTH, expand=True, padx=20)
        
        panels_frame.grid_columnconfigure(0, weight=1)
        panels_frame.grid_columnconfigure(1, weight=1)
        
        left_panel = Frame(panels_frame, bg="white", relief="solid", bd=1)
        left_panel.grid(row=0, column=0, padx=(0,10), sticky="nsew")
        
        Label(
            left_panel,
            text="Add New Subject",
            font=("Segoe UI", 20, "bold"),
            bg="white",
            fg="#2c3e50"
        ).pack(anchor=W, padx=20, pady=20)
        
        Label(
            left_panel,
            text="Subject Name",
            font=("Segoe UI", 12),
            bg="white",
            fg="#666666"
        ).pack(anchor=W, padx=20, pady=(10,5))
        
        self.subject_name_entry = Entry(
            left_panel,
            font=("Segoe UI", 12),
            relief="solid",
            bd=1
        )
        self.subject_name_entry.pack(fill=X, padx=20, pady=(0,15))
        
        Label(
            left_panel,
            text="Subject Code",
            font=("Segoe UI", 12),
            bg="white",
            fg="#666666"
        ).pack(anchor=W, padx=20, pady=(10,5))
        
        self.subject_code_entry = Entry(
            left_panel,
            font=("Segoe UI", 12),
            relief="solid",
            bd=1
        )
        self.subject_code_entry.pack(fill=X, padx=20, pady=(0,20))
        
        Button(
            left_panel,
            text="Add Subject",
            command=self.add_subject,
            font=("Segoe UI", 12),
            bg="#2ecc71",
            fg="white",
            relief="flat",
            padx=30,
            pady=10
        ).pack(pady=20)
        
        right_panel = Frame(panels_frame, bg="white", relief="solid", bd=1)
        right_panel.grid(row=0, column=1, padx=(10,0), sticky="nsew")
        
        Label(
            right_panel,
            text="Existing Subjects",
            font=("Segoe UI", 20, "bold"),
            bg="white",
            fg="#2c3e50"
        ).pack(anchor=W, padx=20, pady=20)
        
        table_container = Frame(right_panel, bg="white")
        table_container.pack(fill=BOTH, expand=True, padx=20)
        
        header_frame = Frame(table_container, bg="#3498db")
        header_frame.pack(fill=X)
        
        header_frame.grid_columnconfigure(0, weight=2)
        header_frame.grid_columnconfigure(1, weight=1)
        header_frame.grid_columnconfigure(2, weight=1)
        
        Label(
            header_frame,
            text="Subject Name",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            anchor="w"
        ).grid(row=0, column=0, sticky="ew")
        
        Label(
            header_frame,
            text="Subject Code",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            anchor="w"
        ).grid(row=0, column=1, sticky="ew")
        
        Label(
            header_frame,
            text="Action",
            font=("Segoe UI", 12, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            anchor="w"
        ).grid(row=0, column=2, sticky="ew")
        
        canvas = Canvas(table_container, bg="white", highlightthickness=0)
        scrollbar = Scrollbar(table_container, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg="white")
        
        scrollable_frame.grid_columnconfigure(0, weight=2)
        scrollable_frame.grid_columnconfigure(1, weight=1)
        scrollable_frame.grid_columnconfigure(2, weight=1)
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_reqwidth())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        subjects = DatabaseManager.get_all_subjects()
        
        for i, (name, code) in enumerate(subjects):
            Label(
                scrollable_frame,
                text=name,
                font=("Segoe UI", 12),
                bg="white",
                anchor="w",
                padx=20,
                pady=10
            ).grid(row=i, column=0, sticky="ew")
            
            Label(
                scrollable_frame,
                text=code,
                font=("Segoe UI", 12),
                bg="white",
                anchor="w",
                padx=20,
                pady=10
            ).grid(row=i, column=1, sticky="ew")
            
            Button(
                scrollable_frame,
                text="Delete",
                command=lambda c=code: self.delete_subject(c),
                font=("Segoe UI", 11),
                bg="#e74c3c",
                fg="white",
                relief="flat",
                padx=15,
                pady=5
            ).grid(row=i, column=2, padx=20, pady=5, sticky="w")
            
            if i < len(subjects) - 1:
                separator = Frame(scrollable_frame, height=1, bg="#e0e0e0")
                separator.grid(row=i+1, column=0, columnspan=3, sticky="ew", padx=20)
        
        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

    def add_subject(self):
        name = self.subject_name_entry.get().strip()
        code = self.subject_code_entry.get().strip().upper()
        
        if not name or not code:
            messagebox.showerror("Error", "Please fill all fields.")
            return
            
        try:
            DatabaseManager.add_subject(name, code)
            messagebox.showinfo("Success", "Subject added successfully!")
            self.subject_name_entry.delete(0, END)
            self.subject_code_entry.delete(0, END)
            self.manage_subjects()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add subject: {str(e)}")

    def delete_subject(self, code):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this subject? This will also delete all marks associated with this subject."):
            try:
                DatabaseManager.delete_subject(code)
                messagebox.showinfo("Success", "Subject deleted successfully!")
                self.manage_subjects()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete subject: {str(e)}")

if __name__ == "__main__":
    DatabaseManager.setup_database()
    root = Tk()
    app = StudentManagementSystem(root)
    root.mainloop()