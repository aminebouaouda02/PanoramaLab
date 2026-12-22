from tkinter import filedialog, messagebox
from concurrent.futures import ThreadPoolExecutor
import customtkinter as ui
from PIL import Image
from stitching import SAMPLES, read, stitch, cv

ui.set_appearance_mode("dark")
accent = "#24d3b0"


class Lab(ui.CTk):
    def __init__(self):
        super().__init__()
        self.title("PanoramaLab   /   Image stitching")
        self.geometry("1080x760")
        self.configure(fg_color="#101622")
        self.pool = ThreadPoolExecutor(1)
        self.views = {}
        self.images = []
        top = ui.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=18)
        ui.CTkLabel(top, text="PanoramaLab", font=("Segoe UI", 26, "bold")).pack(side="left")
        self.buttons = []
        for title, fn in [("Stitch", self.run), ("Open photos", self.choose),
                          ("Demo", lambda: self.load(SAMPLES)), ("Clear", self.clear)]:
            primary = title == "Stitch"
            btn = ui.CTkButton(top, text=title, command=fn, width=110, height=36,
                fg_color=accent if primary else "#283449", text_color="#101622" if primary else "white")
            btn.pack(side="right", padx=4)
            self.buttons.append(btn)
        self.strip = ui.CTkFrame(self, fg_color="#192233", height=110)
        self.strip.pack(fill="x", padx=24)
        self.tabs = ui.CTkSegmentedButton(self, values=["Panorama","Keypoints","Matches",
            "Inliers","Warp","Full blend"], command=self.show, selected_color="#097969")
        self.tabs.pack(pady=14)
        self.tabs.set("Panorama")
        footer = ui.CTkFrame(self, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=24, pady=14)
        self.status = ui.CTkLabel(footer, text="", text_color=accent)
        self.status.pack(side="left")
        ui.CTkButton(footer, text="Save panorama", command=self.save,
                     fg_color="#097969").pack(side="right")
        self.preview = ui.CTkLabel(self, text="Open photos or choose Demo", fg_color="#090f19")
        self.preview.pack(fill="both", expand=True, padx=24)
        self.preview.bind("<Configure>", lambda e: self.show(self.tabs.get()))
        if all(p.exists() for p in SAMPLES):
            self.load(SAMPLES)

    def clear(self):
        self.images = []
        self.views = {}
        for child in self.strip.winfo_children():
            child.destroy()
        self.preview.configure(image=None, text="Open photos or choose Demo")
        self.preview._label.configure(image="")
        self.status.configure(text="Choose 2 to 8 overlapping photos")

    def choose(self):
        paths = filedialog.askopenfilenames(filetypes=[("Photos", "*.jpg *.jpeg *.png")])
        if paths:
            self.load(sorted(paths))

    @staticmethod
    def photo(img, w, h):
        pic = Image.fromarray(cv.cvtColor(img, cv.COLOR_BGR2RGB))
        pic.thumbnail((w,h))
        return ui.CTkImage(dark_image=pic, size=pic.size)

    def load(self, paths):
        try:
            if not 2 <= len(paths) <= 8:
                raise ValueError("Select 2 to 8 photos.")
            images = list(map(read, paths))
        except Exception as error:
            messagebox.showerror("Open photos", str(error))
            return
        self.clear()
        self.images = images
        for i, img in enumerate(images):
            ui.CTkLabel(self.strip, image=self.photo(img, 820//len(images), 82),
                        text=f"{i+1:02}", compound="top").pack(side="left", expand=True, pady=6)
        self.status.configure(text=f"{len(images)} photos   /   Ready to stitch")
        self.preview.configure(text="Click Stitch to build your panorama")

    def run(self):
        if not self.images:
            return
        for btn in self.buttons:
            btn.configure(state="disabled")
        self.status.configure(text="Aligning and blending photos...")
        self.task = self.pool.submit(stitch, self.images)
        self.after(60, self.finish)

    def finish(self):
        if not self.task.done():
            self.after(60, self.finish)
            return
        for btn in self.buttons:
            btn.configure(state="normal")
        try:
            self.views, stats = self.task.result()
            self.tabs.set("Panorama")
            self.show("Panorama")
            self.status.configure(text=stats)
        except Exception as error:
            self.status.configure(text="Alignment failed")
            messagebox.showerror("Stitch", str(error))

    def show(self, name):
        if name in self.views:
            pic = self.photo(self.views[name], max(1,self.preview.winfo_width()-8),
                             max(1,self.preview.winfo_height()-8))
            self.preview.configure(text="", image=pic)

    def save(self):
        if not self.views:
            self.status.configure(text="Stitch photos first")
            return
        path = filedialog.asksaveasfilename(defaultextension=".png",
            filetypes=[("PNG","*.png"),("JPEG","*.jpg")])
        if path:
            try:
                Image.fromarray(cv.cvtColor(self.views["Panorama"], cv.COLOR_BGR2RGB)).save(path)
                self.status.configure(text="Panorama saved")
            except (OSError, ValueError) as error:
                messagebox.showerror("Save", str(error))


if __name__ == "__main__":
    Lab().mainloop()
