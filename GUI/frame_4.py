import tkinter as tk
from pathlib import Path
from tkinter import Canvas, Button, PhotoImage, Frame, Label
import json

class Frame4(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
       
        self.OUTPUT_PATH = Path(__file__).parent.parent  # nhảy ra ngoài GUI
        self.ASSETS_PATH = self.OUTPUT_PATH / "asset" / "frame_4"
        self.DATA_PATH = self.OUTPUT_PATH / "Data" / "cv_results.json"

        self.setup_ui()
        self.show_candidate_info()  # load dữ liệu ứng viên mẫu

    def relative_to_assets(self, path: str) -> Path:
        return self.ASSETS_PATH / Path(path)
   
    def setup_ui(self):
        self.canvas = Canvas(
            self,
            bg="#000000",
            height=880,
            width=1530,
            bd=0,
            highlightthickness=0,
            relief="ridge"
        )
        self.canvas.place(x=0, y=0)
       
        # Background chính
        try:
            self.image_image_1 = PhotoImage(file=self.relative_to_assets("bg.png"))
            self.canvas.create_image(766.0, 440.0, image=self.image_image_1)
        except:
            pass
              
        # Các nút chức năng bên trái
        buttons_data = [
            ("home.png", "home", 81.0, 294.0, self.go_to_frame_2),
            ("add.png", "add", 81.0, 424.0, lambda: print("add clicked")),
            ("statics.png", "statics", 81.0, 554.0, lambda: print("statics clicked")),
            ("setting.png", "setting", 81.0, 684.0, self.go_to_frame_3)
        ]
       
        for image_file, name, x, y, command in buttons_data:
            self.create_button(image_file, name, x, y, command)

        # Nút back nhỏ
        self.button_image_1 = PhotoImage(file=self.relative_to_assets("back_home.png"))
        self.back_home = Button(
            self.canvas,
            image=self.button_image_1,
            borderwidth=0,
            highlightthickness=0,
            command=self.go_to_frame_2,
            relief="flat"
        )
        self.back_home.place(x=246.0, y=162.0, width=54.0, height=24.0)

        # ===== Khung thông tin nhỏ =====
        self.info_frame = Frame(
            self.canvas,
            bg="#111111",
            highlightbackground="white",
            highlightthickness=1
        )
        # đặt vị trí cho gọn trong bg
        self.info_frame.place(x=350, y=150, width=1100, height=600)

    def create_button(self, image_file, name, x, y, command):
        button_image = PhotoImage(file=self.relative_to_assets(image_file))
        button = Button(
            self.canvas,
            image=button_image,
            borderwidth=0,
            highlightthickness=0,
            command=command,
            relief="flat"
        )
        button.image = button_image
        button.place(x=x, y=y, width=100.0, height=100.0)

    def go_to_frame_3(self):
        if self.controller:
            self.controller.show_frame("Frame3")
    
    def go_to_frame_2(self):
        if self.controller:
            self.controller.show_frame("Frame2")

    def show_candidate_info(self, index=0):
        """Hiển thị thông tin ứng viên từ cv_results.json trong info_frame"""
        for widget in self.info_frame.winfo_children():
            widget.destroy()

        try:
            with open(self.DATA_PATH, "r", encoding="utf-8") as f:
                results = json.load(f)

            if not results:
                Label(self.info_frame, text="Chưa có kết quả phân tích",
                      bg="#111111", fg="white", font=("Open Sans", 16)).pack(pady=20)
                return

            data = results[index]

            # Cột trái
            left = Frame(self.info_frame, bg="#111111")
            left.place(x=20, y=20, width=500, height=560)

            Label(left, text=f"Họ và tên: {data.get('CandidateName','')}",
                  bg="#111111", fg="white", font=("Open Sans", 14), anchor="w").pack(anchor="w", pady=5)
            Label(left, text=f"Mã hồ sơ: {data.get('FileName','')}",
                  bg="#111111", fg="white", font=("Open Sans", 14), anchor="w").pack(anchor="w", pady=5)
            Label(left, text=f"Ngành tuyển: {data.get('JobMatched','')}",
                  bg="#111111", fg="white", font=("Open Sans", 14), anchor="w").pack(anchor="w", pady=5)

            # Nhận xét
            Label(left, text="Nhận xét từ Sana:",
                  bg="#111111", fg="white", font=("Open Sans Bold", 14), anchor="w").pack(anchor="w", pady=10)
            Label(left, text=data.get("Summary",""),
                  bg="#222222", fg="white", wraplength=480,
                  justify="left", font=("Open Sans", 12)).pack(fill="x", pady=5)

            # Cột phải
            right = Frame(self.info_frame, bg="#111111")
            right.place(x=540, y=20, width=520, height=560)

            Label(right, text=f"Điểm số từ Sana: {data.get('Score',0)}",
                  bg="#111111", fg="yellow", font=("Open Sans Bold", 20), anchor="w").pack(anchor="w", pady=10)

            Label(right, text="Điểm sáng:",
                  bg="#111111", fg="white", font=("Open Sans Bold", 14), anchor="w").pack(anchor="w", pady=5)

            for s in data.get("Strengths", []):
                Label(right, text=f"• {s}",
                      bg="#111111", fg="white", font=("Open Sans", 12), anchor="w").pack(anchor="w")

            Label(right, text="Điểm yếu:",
                  bg="#111111", fg="white", font=("Open Sans Bold", 14), anchor="w").pack(anchor="w", pady=10)

            for w in data.get("Weaknesses", []):
                Label(right, text=f"- {w}",
                      bg="#111111", fg="white", font=("Open Sans", 12), anchor="w").pack(anchor="w")

        except Exception as e:
            Label(self.info_frame, text=f"Lỗi khi load dữ liệu: {e}",
                  bg="#111111", fg="red", font=("Open Sans", 14)).pack(pady=20)
