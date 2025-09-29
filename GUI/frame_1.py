import tkinter as tk
from pathlib import Path
from tkinter import Canvas, Entry, Button, PhotoImage, messagebox
import json

class Frame1(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.OUTPUT_PATH = Path(__file__).parent.parent
        # Thiết lập đường dẫn assets
        self.ASSETS_PATH = self.OUTPUT_PATH / "asset" / "frame_1"
        
       
        # Đường dẫn đến file authen.json
        self.AUTHEN_PATH = self.OUTPUT_PATH / "Data" / "authen.json"
       
        self.setup_ui()
   
    def relative_to_assets(self, path: str) -> Path:
        return self.ASSETS_PATH / Path(path)
   
    def setup_ui(self):
        self.canvas = Canvas(
            self,
            bg="#FFFFFF",
            height=880,
            width=1530,
            bd=0,
            highlightthickness=0,
            relief="ridge"
        )
        self.canvas.place(x=0, y=0)
       
        # Background
        self.image_image_1 = PhotoImage(file=self.relative_to_assets("BG.png"))
        self.image_1 = self.canvas.create_image(765.0, 440.0, image=self.image_image_1)
       
        # Username Entry
        self.usename_image_1 = PhotoImage(file=self.relative_to_assets("usename.png"))
        self.usename_bg_1 = self.canvas.create_image(1161.5, 309.5, image=self.usename_image_1)
        self.usename = Entry(
            self.canvas,
            bd=0,
            bg="#FFFFFF",
            fg="#000716",
            font=("Open Sans", 16),
            highlightthickness=0
        )
        self.usename.place(x=1000.0, y=286.0, width=323.0, height=45.0)
       
        # Password Entry (ẩn mật khẩu)
        self.password_image_2 = PhotoImage(file=self.relative_to_assets("password.png"))
        self.password_bg_2 = self.canvas.create_image(1162.5, 384.5, image=self.password_image_2)
        self.password = Entry(
            self.canvas,
            bd=0,
            bg="#FFFFFF",
            fg="#000716",
            font=("Open Sans", 16),
            highlightthickness=0,
            show="*"  # Ẩn mật khẩu
        )
        self.password.place(x=1001.0, y=361.0, width=323.0, height=45.0)
       
        # Login Button
        self.button_image_1 = PhotoImage(file=self.relative_to_assets("Dangnhap_button.png"))
        self.Dangnhap_button = Button(
            self.canvas,
            image=self.button_image_1,
            borderwidth=0,
            highlightthickness=0,
            command=self.login_clicked,
            relief="flat"
        )
        self.Dangnhap_button.place(x=728.0, y=433.0, width=611.0, height=60.0)
       
        # Register Button
        self.button_image_2 = PhotoImage(file=self.relative_to_assets("Dangky_button.png"))
        self.Dangky_button = Button(
            self.canvas,
            image=self.button_image_2,
            borderwidth=0,
            highlightthickness=0,
            command=self.register_clicked,
            relief="flat"
        )
        self.Dangky_button.place(x=827.0, y=570.0, width=412.0, height=60.0)
   
    def load_authen_data(self):
        """Đọc dữ liệu từ file authen.json"""
        try:
            with open(self.AUTHEN_PATH, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            messagebox.showerror("Lỗi", "Không tìm thấy file authen.json")
            return []
        except json.JSONDecodeError:
            messagebox.showerror("Lỗi", "File authen.json không đúng định dạng")
            return []
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi đọc file: {str(e)}")
            return []
   
    def validate_login(self, username, password):
        """Kiểm tra thông tin đăng nhập"""
        users = self.load_authen_data()
        
        for user in users:
            if user.get('username') == username and user.get('password') == password:
                return True
        return False
   
    def login_clicked(self):
        username = self.usename.get().strip()
        password = self.password.get().strip()
       
        # Kiểm tra các trường nhập liệu
        if not username or not password:
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu")
            return
       
        # Xác thực thông tin đăng nhập
        if self.validate_login(username, password):
            messagebox.showinfo("Thành công", "Đăng nhập thành công!")
            # Chuyển sang frame khác sau khi login
            self.controller.show_frame("Frame2")
        else:
            messagebox.showerror("Lỗi", "Tên đăng nhập hoặc mật khẩu không đúng")
            # Xóa trường mật khẩu để nhập lại
            self.password.delete(0, tk.END)
   
    def register_clicked(self):
        print("Register button clicked")
        # Có thể thêm chức năng đăng ký ở đây
        # self.controller.show_frame("Frame3")  # Hoặc frame đăng ký