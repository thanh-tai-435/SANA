import tkinter as tk
from pathlib import Path
from tkinter import Canvas, Entry, Button, PhotoImage, messagebox
import json

class Frame3(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
       
        self.OUTPUT_PATH = Path(__file__).parent.parent
        self.ASSETS_PATH = self.OUTPUT_PATH / "asset" / "frame_3"
        self.DATA_PATH = self.OUTPUT_PATH / "Data" / "job_in4.json"
       
        # Biến để lưu trữ các button điều hướng
        self.nav_buttons = {}
        self.current_job_index = 0  # Theo dõi job hiện tại đang hiển thị
        self.job_buttons = []  # Lưu trữ các nút chọn job
       
        self.setup_ui()
        self.load_and_display_jobs()
        self.check_job_count()
        # Tải job đầu tiên khi khởi động
        self.switch_job(0)
   
    def relative_to_assets(self, path: str) -> Path:
        return self.ASSETS_PATH / Path(path)
   
    def load_job_data(self):
        """Đọc dữ liệu từ file JSON và trả về danh sách các job"""
        try:
            with open(self.DATA_PATH, 'r', encoding='utf-8') as file:
                data = json.load(file)
                # Đảm bảo luôn có đúng 3 job
                while len(data) < 3:
                    data.append({"Job Name": "", "Job Description": "", "Job Requirements": ""})
                return data[:3]  # Chỉ lấy tối đa 3 job
        except FileNotFoundError:
            # Tạo file mới với 3 job rỗng nếu file không tồn tại
            empty_data = [{"Job Name": "", "Job Description": "", "Job Requirements": ""} for _ in range(3)]
            self.save_job_data(empty_data)
            return empty_data
        except (json.JSONDecodeError, Exception) as e:
            print(f"Lỗi đọc file JSON: {e}")
            # Trả về 3 job rỗng nếu có lỗi
            return [{"Job Name": "", "Job Description": "", "Job Requirements": ""} for _ in range(3)]
   
    def save_job_data(self, data):
        """Lưu dữ liệu job vào file JSON"""
        try:
            # Đảm bảo chỉ lưu tối đa 3 job
            data = data[:3]
            with open(self.DATA_PATH, 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Lỗi ghi file JSON: {e}")
            messagebox.showerror("Lỗi", f"Không thể lưu dữ liệu: {e}")
            return False
   
    def get_job_count(self):
        """Đếm số job thực sự có dữ liệu (không phải chuỗi rỗng)"""
        data = self.load_job_data()
        count = 0
        for job in data:
            if job.get("Job Name", "").strip():
                count += 1
        return count
   
    def check_job_count(self):
        """Kiểm tra số lượng job và điều chỉnh trạng thái các nút"""
        job_count = self.get_job_count()
       
        # Nếu số job dưới 1, vô hiệu hóa các nút home và add
        if job_count < 1:
            if 'home' in self.nav_buttons:
                self.nav_buttons['home'].config(state="disabled")
            if 'add' in self.nav_buttons:
                self.nav_buttons['add'].config(state="disabled")
            messagebox.showwarning("Cảnh báo", "Cần ít nhất 1 job để sử dụng hệ thống!")
        else:
            # Bình thường hóa trạng thái các nút
            if 'home' in self.nav_buttons:
                self.nav_buttons['home'].config(state="normal")
            if 'add' in self.nav_buttons:
                self.nav_buttons['add'].config(state="normal")
   
    def save_job(self):
        """Lưu job hiện tại vào file JSON"""
        job_name = self.JName.get().strip()
        job_description = self.JD.get("1.0", tk.END).strip()
        job_requirements = self.JR.get("1.0", tk.END).strip()
       
        # Kiểm tra điều kiện số lượng job
        current_jobs = self.load_job_data()
        job_count = self.get_job_count()
       
        # Nếu job name rỗng, coi như xóa job này
        if not job_name:
            # Nếu đây là job cuối cùng và số job hiện tại là 1, không cho phép xóa
            if job_count <= 1 and current_jobs[self.current_job_index].get("Job Name", "").strip():
                messagebox.showerror("Lỗi", "Không thể xóa job cuối cùng!")
                return
       
        # Cập nhật job hiện tại
        current_jobs[self.current_job_index] = {
            "Job Name": job_name,
            "Job Description": job_description,
            "Job Requirements": job_requirements
        }
       
        # Kiểm tra số lượng job sau khi cập nhật
        new_job_count = sum(1 for job in current_jobs if job.get("Job Name", "").strip())
       
        if new_job_count < 1:
            messagebox.showerror("Lỗi", "Phải có ít nhất 1 job!")
            return
        elif new_job_count > 3:
            messagebox.showerror("Lỗi", "Không được vượt quá 3 job!")
            return
       
        # Lưu dữ liệu
        if self.save_job_data(current_jobs):
            messagebox.showinfo("Thành công", f"Đã lưu job {self.current_job_index + 1} thành công!")
            self.load_and_display_jobs()
            self.check_job_count()
            self.update_job_buttons()
   
    def reset_jobs(self):
        """Reset toàn bộ job về trạng thái rỗng"""
        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa toàn bộ job?"):
            empty_jobs = [{"Job Name": "", "Job Description": "", "Job Requirements": ""} for _ in range(3)]
            if self.save_job_data(empty_jobs):
                messagebox.showinfo("Thành công", "Đã reset toàn bộ job!")
                self.load_and_display_jobs()
                self.check_job_count()
                # Xóa nội dung các entry
                self.JName.delete(0, tk.END)
                self.JD.delete("1.0", tk.END)
                self.JR.delete("1.0", tk.END)
                self.update_job_buttons()
   
    def load_and_display_jobs(self):
        """Tải và hiển thị danh sách job lên màn hình"""
        job_data = self.load_job_data()
       
        # Xóa các text cũ trên canvas
        self.canvas.delete("job_text")
       
        # Tọa độ y ban đầu và khoảng cách giữa các dòng
        start_y = 672.0
        line_height = 36.0
       
        # Hiển thị 3 job name
        for i, job in enumerate(job_data[:3]):
            y_position = start_y + (i * line_height)
            job_name = job.get("Job Name", "") or "Trống"
            self.canvas.create_text(
                324.0, y_position,
                anchor="nw",
                text=job_name,
                fill="#FFFFFF",
                font=("Open Sans Regular", 25 * -1),
                tags="job_text"
            )
   
    def switch_job(self, index):
        """Chuyển đổi giữa các job để chỉnh sửa"""
        job_data = self.load_job_data()
        self.current_job_index = index
       
        # Hiển thị dữ liệu job hiện tại lên các entry
        current_job = job_data[index]
       
        # Cập nhật JName Entry
        self.JName.delete(0, tk.END)
        self.JName.insert(0, current_job.get("Job Name", ""))
       
        # Cập nhật JD Text
        self.JD.delete("1.0", tk.END)
        self.JD.insert("1.0", current_job.get("Job Description", ""))
       
        # Cập nhật JR Text
        self.JR.delete("1.0", tk.END)
        self.JR.insert("1.0", current_job.get("Job Requirements", ""))
        
        # Cập nhật trạng thái các nút job
        self.update_job_buttons()
   
    def update_job_buttons(self):
        """Cập nhật màu sắc của các nút job để hiển thị job đang được chọn"""
        for i, btn in enumerate(self.job_buttons):
            if i == self.current_job_index:
                btn.config(bg="#5EB721", fg="white")  # Màu khi được chọn
            else:
                btn.config(bg="#3E66FF", fg="white")  # Màu mặc định
   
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
       
        self.image_image_1 = PhotoImage(file=self.relative_to_assets("bg.png"))
        self.image_1 = self.canvas.create_image(765.0, 440.0, image=self.image_image_1)
       
        # Buttons
        self.buttonreset_image = PhotoImage(file=self.relative_to_assets("reset.png"))
        self.reset = Button(
            self.canvas,
            image=self.buttonreset_image,
            borderwidth=0,
            highlightthickness=0,
            command=self.reset_jobs,
            relief="flat"
        )
        self.reset.place(x=425.0, y=541.0, width=412.0, height=60.0)
       
        self.buttonsave_image = PhotoImage(file=self.relative_to_assets("save.png"))
        self.save = Button(
            self.canvas,
            image=self.buttonsave_image,
            borderwidth=0,
            highlightthickness=0,
            command=self.save_job,
            relief="flat"
        )
        self.save.place(x=872.0, y=541.0, width=412.0, height=60.0)
       
        # Navigation buttons
        nav_buttons = [
            ("home.png", "home", 81.0, 294.0, self.go_to_frame2),
            ("add.png", "add", 81.0, 424.0, lambda: print("add clicked")),
            ("statics.png", "statics", 81.0, 554.0, lambda: print("statics clicked")),
            ("setting.png", "setting", 81.0, 684.0, lambda: print("setting clicked"))
        ]
       
        for image_file, name, x, y, command in nav_buttons:
            button = self.create_nav_button(image_file, name, x, y, command)
            self.nav_buttons[name] = button
       
        # Job selection buttons - Thêm các nút để chọn job cần chỉnh sửa
        for i in range(3):
            y_position = 672.0 + (i * 36.0)
            btn = Button(
                self.canvas,
                text=f"Job {i+1}",
                font=("Open Sans", 12),
                bg="#3E66FF",
                fg="white",
                command=lambda idx=i: self.switch_job(idx)
            )
            btn.place(x=1100.0, y=y_position-20, width=200.0, height=35.0)
            self.job_buttons.append(btn)
       
        # Entries
        # JName Entry
        self.JName = Entry(
            self.canvas,
            bd=0,
            bg="#FFFFFF",
            font=("Open Sans", 12),
            fg="#000716",
            highlightthickness=0
        )
        self.JName.place(
            x=296.0,
            y=189.0,
            width=1110.0,
            height=36.0
        )

        # JD Text
        self.JD = tk.Text(
            self.canvas,
            bd=0,
            bg="#FFFFFF",
            font=("Open Sans", 12),
            fg="#000716",
            highlightthickness=0,
            wrap=tk.WORD
        )
        self.JD.place(
            x=296.0,
            y=292.0,
            width=1110.0,
            height=64.0
        )

        # JR Text
        self.JR = tk.Text(
            self.canvas,
            bd=0,
            bg="#FFFFFF",
            font=("Open Sans", 12),
            fg="#000716",
            highlightthickness=0,
            wrap=tk.WORD
        )
        self.JR.place(
            x=296.0,
            y=429.0,
            width=1110.0,
            height=64.0
        )
        
        # Label hiển thị job hiện tại
        self.current_job_label = tk.Label(
            self.canvas,
            text="Đang chỉnh sửa: Job 1",
            font=("Open Sans", 14),
            bg="#E0E0E0",
            fg="#000000"
        )
        self.current_job_label.place(x=296.0, y=150.0, width=300.0, height=30.0)
   
    def create_nav_button(self, image_file, name, x, y, command):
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
        return button

    def go_to_frame2(self):
        """Chuyển về Frame2 khi nhấn nút home"""
        # Kiểm tra số lượng job trước khi cho phép chuyển frame
        job_count = self.get_job_count()
        if job_count < 1:
            messagebox.showerror("Lỗi", "Không thể thoát khi chưa có job nào!")
            return
           
        if self.controller:
            self.controller.show_frame("Frame2")
        else:
            print("Home button clicked - Chuyển đến Frame2")