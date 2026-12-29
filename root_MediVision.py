#!/usr/bin/env python3
"""
MediVision - a single-file medicine image recognition desktop app.
The app generates a demo image dataset on first run and trains an SVM classifier.
Demo images are synthetic; they are not sufficient for real medical identification.
"""

import os
import sys
import subprocess


APP_DIR = os.path.join(os.path.expanduser("~"), ".medivision")
os.makedirs(APP_DIR, exist_ok=True)


def bootstrap():
    missing = []
    for module in ("PIL", "numpy", "cv2", "sklearn", "joblib"):
        try:
            __import__(module)
        except Exception:
            missing.append(module)
    if not missing:
        return

    print("First run: preparing MediVision dependencies in your user folder...")
    venv_python = os.path.join(APP_DIR, "venv", "Scripts", "python.exe")
    if os.name != "nt":
        venv_python = os.path.join(APP_DIR, "venv", "bin", "python")

    if not os.path.exists(venv_python):
        try:
            subprocess.run([sys.executable, "-m", "venv", os.path.join(APP_DIR, "venv")], check=True)
        except Exception as exc:
            raise RuntimeError(
                "Could not create a private Python environment.\n"
                "Install Python venv support, for example: apt install python3-venv"
            ) from exc

    try:
        subprocess.run(
            [venv_python, "-m", "pip", "install", "--upgrade",
             "Pillow", "numpy", "opencv-python-headless", "scikit-learn", "joblib"],
            check=True,
        )
        print("Dependencies installed. Starting MediVision...")
    except Exception as exc:
        raise RuntimeError(
            "Could not install the private dependencies.\n"
            "Check your internet connection and try again."
        ) from exc

    os.execv(venv_python, [venv_python] + sys.argv)


bootstrap()

import threading
import tkinter as tk
from tkinter import filedialog, ttk

import cv2
import joblib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageTk
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


COLORS = {
    "bg": "#eef3f8",
    "panel": "#ffffff",
    "nav": "#11243f",
    "primary": "#246bfd",
    "primary_dark": "#194fbd",
    "text": "#172033",
    "muted": "#718096",
    "success": "#12a66a",
    "warning": "#f59e0b",
    "line": "#e3e9f2",
}

MEDICINES = {
    "Aspirin": {"pill": "#c83f51", "box": "#f3dce1", "text": "#7d1f2e"},
    "Vitamin C": {"pill": "#f2a51a", "box": "#fff0c7", "text": "#805500"},
    "Paracetamol": {"pill": "#41a56a", "box": "#dcefe3", "text": "#1f6c40"},
    "Ibuprofen": {"pill": "#f0c91d", "box": "#fff1aa", "text": "#756000"},
    "Amoxicillin": {"pill": "#8b63c7", "box": "#e8dff4", "text": "#4d2e77"},
    "Cetirizine": {"pill": "#4aa4b5", "box": "#d9eef2", "text": "#27646e"},
}


class MedicineClassifier:
    def __init__(self):
        self.model_path = os.path.join(APP_DIR, "medicine_model.joblib")
        self.model = None
        self.classes = []
        self.loaded = False

    def extract_features(self, image_path):
        try:
            # Read image using PIL to support Unicode paths on Windows
            pil_image = Image.open(image_path).convert("RGB")

            # Convert PIL image to OpenCV format
            image = np.array(pil_image)
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        except Exception as exc:
            raise ValueError(f"Could not read image: {exc}")

        image = cv2.resize(image, (128, 128))
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        dx = np.zeros_like(gray)
        dy = np.zeros_like(gray)

        dx[:, 1:-1] = gray[:, 2:] - gray[:, :-2]
        dy[1:-1, :] = gray[2:, :] - gray[:-2, :]

        magnitude = np.sqrt(dx * dx + dy * dy)
        angle = (np.degrees(np.arctan2(dy, dx)) + 180) % 180

        hog_features = []

        for y in range(0, 128, 16):
            for x in range(0, 128, 16):
                cell_mag = magnitude[y:y + 16, x:x + 16]
                cell_ang = angle[y:y + 16, x:x + 16]
                hist = np.zeros(9, dtype=np.float32)

                for row in range(16):
                    for column in range(16):
                        index = int(cell_ang[row, column] / 20) % 9
                        hist[index] += cell_mag[row, column]

                hog_features.extend(
                    hist / (np.linalg.norm(hist) + 1e-7)
                )

        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        histograms = []

        for channel, bins, limit in (
                (0, 16, 180),
                (1, 8, 256),
                (2, 8, 256)
        ):
            hist = cv2.calcHist(
                [hsv], [channel], None, [bins], [0, limit]
            ).reshape(-1)

            histograms.append(hist / (hist.sum() + 1e-7))

        features = np.concatenate([
            np.asarray(hog_features),
            *histograms
        ])

        return features

    def train(self, dataset_dir):
        samples = []
        labels = []
        for class_name in sorted(os.listdir(dataset_dir)):
            class_dir = os.path.join(dataset_dir, class_name)
            if not os.path.isdir(class_dir):
                continue
            for filename in sorted(os.listdir(class_dir)):
                if filename.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".webp")):
                    samples.append(self.extract_features(os.path.join(class_dir, filename)))
                    labels.append(class_name)

        if len(samples) < 4:
            raise ValueError("Training dataset needs at least 4 images.")

        X = np.vstack(samples)
        y = np.asarray(labels)
        self.classes = sorted(set(labels))
        counts = {name: int(np.sum(y == name)) for name in self.classes}
        can_split = len(self.classes) > 1 and min(counts.values()) >= 2
        accuracy = 100.0

        if can_split:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, random_state=42, stratify=y
            )
            model = make_pipeline(
                StandardScaler(),
                SVC(C=10, gamma="scale", probability=True, class_weight="balanced", random_state=42),
            )
            model.fit(X_train, y_train)
            accuracy = float(model.score(X_test, y_test) * 100)
        else:
            model = make_pipeline(
                StandardScaler(),
                SVC(C=10, gamma="scale", probability=True, class_weight="balanced", random_state=42),
            )
            model.fit(X, y)

        payload = {"model": model, "classes": self.classes}
        joblib.dump(payload, self.model_path)
        self.model = model
        self.loaded = True
        return {"classes": len(self.classes), "samples": len(samples), "accuracy": accuracy}

    def load(self):
        if not os.path.exists(self.model_path):
            self.loaded = False
            return False
        payload = joblib.load(self.model_path)
        self.model = payload["model"]
        self.classes = payload["classes"]
        self.loaded = True
        return True

    def predict(self, image_path, top_k=3):
        if not self.loaded:
            raise RuntimeError("Model is not trained.")
        features = self.extract_features(image_path).reshape(1, -1)
        probabilities = self.model.predict_proba(features)[0]
        order = np.argsort(probabilities)[::-1][:top_k]
        labels = list(self.model.classes_)
        return [
            {"label": str(labels[index]), "confidence": float(probabilities[index] * 100)}
            for index in order
        ]


def create_demo_images():
    root = os.path.join(APP_DIR, "demo_images")
    rng = np.random.default_rng(42)
    for medicine, colors in MEDICINES.items():
        folder = os.path.join(root, medicine)
        os.makedirs(folder, exist_ok=True)
        for index in range(18):
            image = Image.new("RGB", (512, 512), colors["box"])
            draw = ImageDraw.Draw(image)

            # A synthetic medicine box, not a photograph of a real product.
            draw.rounded_rectangle((46, 54, 466, 458), radius=24,
                                   fill="#ffffff", outline="#b9c4d2", width=5)
            draw.rectangle((46, 54, 466, 150), fill=colors["pill"])
            try:
                font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
                font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
            except OSError:
                font_big = ImageFont.load_default()
                font_small = ImageFont.load_default()
            draw.text((256, 102), medicine, fill="#ffffff", font=font_big, anchor="mm")
            draw.text((256, 190), "MEDICAL DEMO", fill=colors["text"], font=font_small, anchor="mm")
            draw.text((256, 230), "SYNTHETIC PACKAGE", fill="#69758a", font=font_small, anchor="mm")

            # Add pill and subtle variations to increase feature diversity.
            pill_x = 256 + int(rng.integers(-24, 25))
            pill_y = 330 + int(rng.integers(-18, 19))
            angle = int(rng.integers(-25, 26))
            pill = Image.new("RGBA", (150, 80), (0, 0, 0, 0))
            pd = ImageDraw.Draw(pill)
            pd.ellipse((10, 8, 140, 72), fill=colors["pill"] + "e0", outline="#ffffff", width=3)
            pd.line((75, 8, 75, 72), fill="#ffffff", width=3)
            pill = pill.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
            image.paste(pill, (pill_x - pill.width // 2, pill_y - pill.height // 2), pill)

            shift = int(rng.integers(-8, 9))
            image = image.rotate(shift, resample=Image.Resampling.BICUBIC,
                                 fillcolor=colors["box"])
            image.save(os.path.join(folder, f"{index:02d}.jpg"), quality=92)
    return root


class MediVisionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MediVision - Medicine Recognition")
        self.geometry("1180x760")
        self.minsize(980, 680)
        self.configure(bg=COLORS["bg"])

        self.classifier = MedicineClassifier()
        self.preview_image = None
        self.camera_image = None
        self.camera = None
        self.camera_running = False
        self.dataset_dir = create_demo_images()

        self.build_ui()
        self.check_model()

    def build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        sidebar = tk.Frame(self, bg=COLORS["nav"], width=235)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        brand = tk.Frame(sidebar, bg=COLORS["nav"])
        brand.pack(fill="x", padx=22, pady=(24, 30))
        tk.Label(brand, text="M", font=("Segoe UI", 20, "bold"),
                 bg="#3d78ef", fg="white", width=2, height=1).pack(side="left")
        tk.Label(brand, text=" MediVision", font=("Segoe UI", 16, "bold"),
                 bg=COLORS["nav"], fg="white").pack(side="left", padx=8)

        for index, (label, icon) in enumerate([
            ("Overview", "●"), ("Scan Medicine", "▣"),
            ("Training", "◎"), ("Results", "◫"),
        ]):
            active = index == 1
            row = tk.Frame(sidebar, bg="#1d365b" if active else COLORS["nav"])
            row.pack(fill="x", padx=12, pady=3)
            tk.Label(row, text=icon, font=("Segoe UI", 14),
                     bg=row["bg"], fg="white" if active else "#a9c5ee",
                     width=3).pack(side="left")
            tk.Label(row, text=label, font=("Segoe UI", 11),
                     bg=row["bg"], fg="white" if active else "#b9c5d8").pack(side="left", pady=11)

        tk.Label(sidebar, text="MEDICINE AI  •  DEMO v1.0",
                 font=("Segoe UI", 8), bg=COLORS["nav"], fg="#7890ac").pack(side="bottom", pady=18)

        main = tk.Frame(self, bg=COLORS["bg"])
        main.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=1)

        header = tk.Frame(main, bg=COLORS["bg"])
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        tk.Label(header, text="Medicine Recognition", font=("Segoe UI", 22, "bold"),
                 bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left")
        self.model_status = tk.Label(header, text="Model: Not trained",
                                     font=("Segoe UI", 9), bg="#dde7f5",
                                     fg=COLORS["muted"], padx=12, pady=6)
        self.model_status.pack(side="right")

        left = tk.Frame(main, bg=COLORS["panel"], highlightthickness=1,
                        highlightbackground=COLORS["line"])
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        right = tk.Frame(main, bg=COLORS["panel"], highlightthickness=1,
                         highlightbackground=COLORS["line"])
        right.grid(row=1, column=1, sticky="nsew", padx=(12, 0))

        tk.Label(left, text="Medicine image", font=("Segoe UI", 12, "bold"),
                 bg=COLORS["panel"], fg=COLORS["text"]).pack(anchor="w", padx=20, pady=(18, 10))
        self.preview = tk.Label(left, text="Choose or capture an image\n\nPNG • JPG • JPEG",
                                font=("Segoe UI", 11), bg="#f7f9fc", fg=COLORS["muted"])
        self.preview.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        self.preview.bind("<Button-1>", lambda event: self.choose_image())

        actions = tk.Frame(left, bg=COLORS["panel"])
        actions.pack(fill="x", padx=20, pady=(0, 18))
        self.primary_button("Choose Image", actions, self.choose_image).pack(
            side="left", fill="x", expand=True, padx=(0, 5))
        self.outline_button("Open Camera", actions, self.toggle_camera).pack(
            side="left", fill="x", expand=True, padx=(5, 0))

        tk.Label(right, text="Analysis", font=("Segoe UI", 12, "bold"),
                 bg=COLORS["panel"], fg=COLORS["text"]).pack(anchor="w", padx=20, pady=(18, 14))
        self.result_name = tk.Label(right, text="Awaiting image",
                                    font=("Segoe UI", 20, "bold"),
                                    bg=COLORS["panel"], fg=COLORS["text"], wraplength=430)
        self.result_name.pack(anchor="w", padx=20)
        self.confidence_label = tk.Label(
            right, text="Upload or capture an image to begin",
            font=("Segoe UI", 10), bg=COLORS["panel"], fg=COLORS["muted"])
        self.confidence_label.pack(anchor="w", padx=20, pady=(5, 14))
        self.confidence = ttk.Progressbar(right, length=300, mode="determinate")
        self.confidence.pack(fill="x", padx=20)

        tk.Frame(right, bg=COLORS["line"], height=1).pack(fill="x", padx=20, pady=18)
        tk.Label(right, text="Top matches", font=("Segoe UI", 10, "bold"),
                 bg=COLORS["panel"], fg=COLORS["muted"]).pack(anchor="w", padx=20)
        self.matches = tk.Frame(right, bg=COLORS["panel"])
        self.matches.pack(fill="x", padx=20, pady=(8, 10))

        tk.Frame(right, bg=COLORS["line"], height=1).pack(fill="x", padx=20, pady=12)
        training = tk.Frame(right, bg=COLORS["panel"])
        training.pack(fill="x", padx=20)
        tk.Label(training, text="Synthetic demo dataset",
                 font=("Segoe UI", 10, "bold"),
                 bg=COLORS["panel"], fg=COLORS["muted"]).pack(side="left")
        self.outline_button("Choose Dataset", training, self.choose_dataset).pack(side="right")
        self.primary_button("Train Model", training, self.train_model).pack(
            side="right", padx=(0, 8))

        self.status_bar = tk.Label(main, text="", font=("Segoe UI", 9),
                                   bg=COLORS["bg"], fg=COLORS["muted"], anchor="w")
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))

    def primary_button(self, text, parent, command):
        return tk.Button(parent, text=text, command=command, font=("Segoe UI", 9, "bold"),
                         bg=COLORS["primary"], fg="white",
                         activebackground=COLORS["primary_dark"], activeforeground="white",
                         relief="flat", padx=14, pady=9, cursor="hand2")

    def outline_button(self, text, parent, command):
        return tk.Button(parent, text=text, command=command, font=("Segoe UI", 9),
                         bg="white", fg=COLORS["text"], activebackground="#f1f5fa",
                         relief="solid", bd=1, padx=12, pady=8, cursor="hand2")

    def set_status(self, text):
        self.status_bar.configure(text=text)

    def check_model(self):
        if self.classifier.load():
            count = len(self.classifier.classes)
            self.model_status.configure(text=f"Model ready • {count} classes",
                                        bg="#dff4e9", fg=COLORS["success"])
            self.set_status(f"Loaded model with {count} classes")
        else:
            self.set_status(f"Demo images created in: {self.dataset_dir}")

    def choose_image(self):
        path = filedialog.askopenfilename(
            title="Choose medicine image",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.webp")])
        if path:
            self.predict_image(path)

    def predict_image(self, path):
        try:
            image = Image.open(path).convert("RGB")
            image.thumbnail((520, 420))
            self.preview_image = ImageTk.PhotoImage(image)
            self.preview.configure(image=self.preview_image, text="")
        except Exception as exc:
            self.set_status(f"Could not open image: {exc}")
            return

        if not self.classifier.loaded:
            self.result_name.configure(text="Model not trained", fg=COLORS["warning"])
            self.confidence_label.configure(text="Train the demo model first")
            self.confidence["value"] = 0
            return
        try:
            predictions = self.classifier.predict(path)
            top = predictions[0]
            self.result_name.configure(text=top["label"], fg=COLORS["text"])
            self.confidence_label.configure(text=f"Confidence: {top['confidence']:.1f}%")
            self.confidence["value"] = top["confidence"]
            self.show_matches(predictions)
            self.set_status(f"Analyzed: {os.path.basename(path)}")
        except Exception as exc:
            self.result_name.configure(text="Analysis failed", fg="#d13b4c")
            self.confidence_label.configure(text=str(exc))

    def show_matches(self, predictions):
        for child in self.matches.winfo_children():
            child.destroy()
        for item in predictions:
            row = tk.Frame(self.matches, bg=COLORS["panel"])
            row.pack(fill="x", pady=4)
            tk.Label(row, text=item["label"], font=("Segoe UI", 9),
                     bg=COLORS["panel"], fg=COLORS["text"], anchor="w").pack(side="left")
            tk.Label(row, text=f"{item['confidence']:.1f}%",
                     font=("Segoe UI", 9, "bold"),
                     bg=COLORS["panel"], fg=COLORS["primary"], anchor="e").pack(side="right")

    def choose_dataset(self):
        folder = filedialog.askdirectory(title="Choose dataset folder")
        if folder:
            self.dataset_dir = folder
            self.set_status(f"Dataset selected: {folder}")

    def train_model(self):
        def run():
            self.after(0, lambda: self.set_status("Training in progress..."))
            try:
                result = self.classifier.train(self.dataset_dir)
                self.after(0, lambda: self.training_complete(result))
            except Exception as exc:
                self.after(0, lambda: self.training_failed(str(exc)))
        threading.Thread(target=run, daemon=True).start()

    def training_complete(self, result):
        self.model_status.configure(text=f"Model ready • {result['classes']} classes",
                                    bg="#dff4e9", fg=COLORS["success"])
        self.set_status(
            f"Training complete: {result['samples']} images • "
            f"accuracy {result['accuracy']:.1f}%")

    def training_failed(self, message):
        self.model_status.configure(text="Training failed", bg="#fde7e9", fg="#c62838")
        self.set_status(message)

    def toggle_camera(self):
        if self.camera_running:
            self.camera_running = False
            if self.camera:
                self.camera.release()
            self.set_status("Camera stopped")
            return

        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            camera.release()
            self.set_status("Could not access camera")
            return
        self.camera = camera
        self.camera_running = True
        self.set_status("Camera active")
        threading.Thread(target=self.camera_loop, daemon=True).start()

    def camera_loop(self):
        while self.camera_running:
            ok, frame = self.camera.read()
            if not ok:
                continue
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(frame)
            image.thumbnail((520, 420))
            photo = ImageTk.PhotoImage(image)
            self.camera_image = photo
            self.after(0, lambda img=photo: self.preview.configure(image=img, text=""))
        if self.camera:
            self.camera.release()


if __name__ == "__main__":
    MediVisionApp().mainloop()
