import tkinter as tk
from pathlib import Path
from tkinter import Canvas, Button, PhotoImage, Scrollbar, Frame, filedialog, messagebox
import json, shutil, threading, itertools, time, os
from PyPDF2 import PdfReader
from openai import OpenAI

# ⚠️ Đặt API key (sửa lại cho đúng key của bạn)
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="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"
)

def pdf_to_text(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"
    return text.strip()

def evaluate_cv(cv_text, job):
    """Gọi API phân tích CV theo từng job"""
    prompt = f"""
    Bạn là chuyên gia tuyển dụng.
    Hãy đánh giá mức độ phù hợp của CV sau với công việc: {job['Job Name']}.

    CV:
    {cv_text}

    Job Description:
    {job['Job Description']}

    Job Requirements:
    {job['Job Requirements']}

    ⚠️ Trả về **chỉ JSON hợp lệ**, không kèm text giải thích.
    Cấu trúc:
    {{
      "score": (số 0-100),
      "strengths": ["..."],
      "weaknesses": ["..."],
      "summary": "...",
      "job_name": "{job['Job Name']}"
    }}
    """
    response = client.chat.completions.create(
        model="deepseek/deepseek-r1-0528-qwen3-8b:free",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    return response.choices[0].message.content


class DetailFrame(tk.Frame):
    def __init__(self, parent, data, assets_path):
        tk.Frame.__init__(self, parent, bg="#000000")
        self.assets_path = assets_path
        self.data = data
        self.setup_ui()

    def relative_to_assets(self, path: str) -> Path:
        return self.assets_path / Path(path)

    def setup_ui(self):
        canvas = Canvas(self, bg="#000000", height=211, width=1193,
                        bd=0, highlightthickness=0, relief="ridge")
        canvas.pack()

        # Background
        image_image_1 = PhotoImage(file=self.relative_to_assets("details_bg.png"))
        canvas.image_1 = image_image_1
        canvas.create_image(596.0, 105.0, image=image_image_1)

        # Thông tin ứng viên
        canvas.create_text(92.0, 44.0, anchor="nw",
                           text=self.data.get("Họ và tên", ""),
                           fill="#000000", font=("Open Sans Bold", -30))
        canvas.create_text(442.0, 32.0, anchor="nw",
                           text=str(self.data.get("Diểm số", "")),
                           fill="#000000", font=("Open Sans Bold", -80))
        canvas.create_text(920.0, 60.0, anchor="nw",
                           text=self.data.get("Ngày duyệt hồ sơ", ""),
                           fill="#000000", font=("Open Sans Bold", -20))
        canvas.create_text(92.0, 95.0, anchor="nw",
                           text=self.data.get("Nghề nghiệp 1", ""),
                           fill="#000000", font=("Open Sans Regular", -25))
        canvas.create_text(92.0, 134.0, anchor="nw",
                           text=self.data.get("Nghề nghiệp 2", ""),
                           fill="#000000", font=("Open Sans Regular", -25))

        # Status theo điểm
        score = self.data.get("Diểm số", 0)
        if score >= 80:
            status_image = PhotoImage(file=self.relative_to_assets("status_green.png"))
        elif score >= 50:
            status_image = PhotoImage(file=self.relative_to_assets("status_yellow.png"))
        else:
            status_image = PhotoImage(file=self.relative_to_assets("status_red.png"))

        canvas.status_image = status_image
        canvas.create_image(1092.0, 107.0, image=status_image)


class Frame2(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.OUTPUT_PATH = Path(__file__).parent.parent
        self.ASSETS_PATH = self.OUTPUT_PATH / "asset" / "frame_2"
        self.setup_ui()
        self.load_applicators()

    def relative_to_assets(self, path: str) -> Path:
        return self.ASSETS_PATH / Path(path)

    def setup_ui(self):
        self.canvas = Canvas(self, bg="#000000", height=880, width=1530,
                             bd=0, highlightthickness=0, relief="ridge")
        self.canvas.place(x=0, y=0)

        self.image_image_1 = PhotoImage(file=self.relative_to_assets("bg.png"))
        self.canvas.create_image(766.0, 440.0, image=self.image_image_1)

        buttons_data = [
            ("home.png", "home", 81.0, 294.0, lambda: print("home clicked")),
            ("add.png", "add", 81.0, 424.0, self.upload_file),
            ("statics.png", "statics", 81.0, 554.0, lambda: self.controller.show_frame("Frame4")),
            ("setting.png", "setting", 81.0, 684.0, lambda: print("setting clicked"))
        ]
        for image_file, name, x, y, command in buttons_data:
            self.create_button(image_file, name, x, y, command)

        self.create_scrollable_frame()

    def create_button(self, image_file, name, x, y, command):
        button_image = PhotoImage(file=self.relative_to_assets(image_file))
        button = Button(self.canvas, image=button_image, borderwidth=0,
                        highlightthickness=0, command=command, relief="flat")
        button.image = button_image
        button.place(x=x, y=y, width=100.0, height=100.0)

    def create_scrollable_frame(self):
        self.container = Frame(self, bg="#000000")
        self.container.place(x=229, y=313, width=1220, height=498)

        self.canvas_scroll = Canvas(self.container, bg="#000000",
                                    width=1220, height=498, bd=0, highlightthickness=0)
        self.scrollbar = Scrollbar(self.container, orient="vertical",
                                   command=self.canvas_scroll.yview)
        self.canvas_scroll.configure(yscrollcommand=self.scrollbar.set)
        self.scrollable_frame = Frame(self.canvas_scroll, bg="#000000")
        self.canvas_scroll.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        self.scrollable_frame.bind("<Configure>",
                                   lambda e: self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all")))
        self.scrollbar.pack(side="right", fill="y")
        self.canvas_scroll.pack(side="left", fill="both", expand=True)
        self.bind_mousewheel(self.canvas_scroll, self.scrollable_frame)

    def bind_mousewheel(self, canvas, widget):
        widget.bind("<MouseWheel>", lambda e: self.on_mousewheel(e, canvas))
        for child in widget.winfo_children():
            self.bind_mousewheel(canvas, child)

    def on_mousewheel(self, event, canvas):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def upload_file(self):
        file_path = filedialog.askopenfilename(
            title="Chọn file CV ứng viên",
            filetypes=[("PDF Files", "*.pdf")]
        )
        if not file_path:
            return

        dest_folder = self.OUTPUT_PATH / "Data"
        dest_folder.mkdir(parents=True, exist_ok=True)
        dest_path = dest_folder / Path(file_path).name

        if dest_path.exists():
            messagebox.showwarning("Cảnh báo", f"File '{dest_path.name}' đã tồn tại!")
            return
        shutil.copy(file_path, dest_path)

        # ===== Loading window =====
        loading = tk.Toplevel(self)
        loading.title("Đang phân tích")
        tk.Label(loading,
                 text="SANA đang phân tích CV theo các yêu cầu công việc...",
                 font=("Open Sans", 12)).pack(padx=20, pady=10)
        spinner_label = tk.Label(loading, font=("Open Sans", 18))
        spinner_label.pack(pady=10)

        def animate_spinner():
            for c in itertools.cycle(["|", "/", "-", "\\"]):
                spinner_label.config(text=c)
                loading.update_idletasks()
                time.sleep(0.1)
                if not getattr(loading, "running", True):
                    break

        loading.running = True
        threading.Thread(target=animate_spinner, daemon=True).start()

        def process():
            try:
                cv_text = pdf_to_text(dest_path)

                # Đọc danh sách jobs từ job_in4.json
                job_file = self.OUTPUT_PATH / "Data" / "job_in4.json"
                with open(job_file, "r", encoding="utf-8") as f:
                    jobs = json.load(f)

                results = []
                for job in jobs:
                    if job["Job Name"].strip():
                        result_str = evaluate_cv(cv_text, job)
                        try:
                            result = json.loads(result_str)
                            results.append({
                                "FileName": dest_path.name,
                                "CandidateName": Path(file_path).stem,
                                "JobMatched": result.get("job_name", job["Job Name"]),
                                "Score": result.get("score", 0),
                                "Strengths": result.get("strengths", []),
                                "Weaknesses": result.get("weaknesses", []),
                                "Summary": result.get("summary", "")
                            })
                        except json.JSONDecodeError:
                            print("Kết quả không hợp lệ:", result_str)

                # Lưu kết quả vào file riêng
                results_file = self.OUTPUT_PATH / "Data" / "cv_results.json"
                if results_file.exists():
                    with open(results_file, "r", encoding="utf-8") as f:
                        old_data = json.load(f)
                else:
                    old_data = []

                old_data.extend(results)

                with open(results_file, "w", encoding="utf-8") as f:
                    json.dump(old_data, f, ensure_ascii=False, indent=2)

                loading.running = False
                loading.destroy()
                messagebox.showinfo("Hoàn tất", "SANA đã phân tích xong!\nKết quả lưu tại Data/cv_results.json")

            except Exception as e:
                loading.running = False
                loading.destroy()
                messagebox.showerror("Lỗi", f"Không thể phân tích file: {e}")

        threading.Thread(target=process, daemon=True).start()

    def load_applicators(self):
        """Vẫn load applicator.json để show ứng viên có sẵn"""
        try:
            with open(self.OUTPUT_PATH / "Data" / "applicator.json", "r", encoding="utf-8") as file:
                applicators = json.load(file)
            for widget in self.scrollable_frame.winfo_children():
                widget.destroy()
            for applicator in applicators:
                detail_frame = DetailFrame(self.scrollable_frame, applicator, self.ASSETS_PATH)
                detail_frame.pack(fill="x", padx=10, pady=5)
                self.bind_mousewheel(self.canvas_scroll, detail_frame)
            self.scrollable_frame.update_idletasks()
            self.canvas_scroll.configure(scrollregion=self.canvas_scroll.bbox("all"))
        except Exception as e:
            print(f"Lỗi khi đọc file applicator.json: {e}")
