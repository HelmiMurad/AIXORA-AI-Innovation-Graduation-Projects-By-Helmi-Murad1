
from pathlib import Path

dataset_path = Path("../dataset")
image_extensions = {".jpg", ".jpeg", ".png"}

for folder in dataset_path.rglob("*"):
    if folder.is_dir():
        images = [
            file for file in folder.iterdir()
            if file.is_file() and file.suffix.lower() in image_extensions
        ]

        if images:
            print(f"{folder.name}: {len(images)} images")
