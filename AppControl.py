import tkinter as tk
from GUI.frame_1 import Frame1
from GUI.frame_2 import Frame2
from GUI.frame_3 import Frame3
from GUI.frame_4 import Frame4
class AppController:
    def __init__(self, window):
        self.window = window
        self.frames = {}
        self.current_frame = None
    
    def register_frame(self, name, frame):
        self.frames[name] = frame
    
    def show_frame(self, name):
        # Ẩn frame hiện tại
        if self.current_frame:
            self.current_frame.grid_remove()
        
        # Hiển thị frame mới
        frame = self.frames.get(name)
        if frame:
            frame.grid(row=0, column=0, sticky="nsew")
            self.current_frame = frame
            self.window.update_idletasks()  # Cập nhật giao diện

class Main(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.controller = AppController(self)
        
        # Cấu hình cửa sổ chính
        self.geometry("1530x880")
        self.title("Application")
        self.resizable(False, False)
        
        # Định vị cửa sổ giữa màn hình
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - 1530) // 2
        y = (screen_height - 880) // 2
        self.geometry(f"1530x880+{x}+{y}")
        
        # Tạo container chứa tất cả các frame
        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        
        # Khởi tạo và lưu trữ tất cả các frame
        for F in (Frame1, Frame2, Frame3,Frame4):
            frame_name = F.__name__
            frame = F(parent=container, controller=self.controller)
            self.controller.register_frame(frame_name, frame)
            # TẤT CẢ CÁC FRAME ĐỀU ĐƯỢC TẠO NHƯNG ẨN ĐI
            frame.grid(row=0, column=0, sticky="nsew")
            frame.grid_remove()  # Ẩn frame ngay sau khi tạo
        
        # Hiển thị Frame1 làm trang đầu tiên
        self.controller.show_frame("Frame1")

if __name__ == "__main__":
    app = Main()
    app.mainloop()