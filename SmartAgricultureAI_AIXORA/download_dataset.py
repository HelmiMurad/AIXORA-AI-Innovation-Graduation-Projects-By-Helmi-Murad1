
from datasets import load_dataset
from pathlib import Path

print("Loading PlantVillage color dataset...")

dataset = load_dataset("mohanty/PlantVillage")

output_path = Path("dataset/plantvillage_color")
output_path.mkdir(parents=True, exist_ok=True)

tomato_classes = {
    "healthy": "Healthy",
    "Early_blight": "Early_Blight",
    "Late_blight": "Late_Blight"
}
for split in dataset:
    print(f"Processing {split}...")

    for index, item in enumerate(dataset[split]):
        disease = item["disease"]
        if item["crop"] != "Tomato":
            continue

        if disease not in tomato_classes:
            continue

        folder_name = tomato_classes[disease]
        class_path = output_path / folder_name
        class_path.mkdir(parents=True, exist_ok=True)

        image = item["image"].convert("RGB")

        filename = f"{split}_{index}.jpg"
        image.save(class_path / filename, quality=95)

print("All tomato color images saved successfully!")
