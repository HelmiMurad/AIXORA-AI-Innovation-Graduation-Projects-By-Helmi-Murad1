
import tensorflow as tf
from tensorflow.keras import layers, models
from pathlib import Path

# Dataset path
dataset_path = Path("dataset/tomato")

# Load images
train_data = tf.keras.utils.image_dataset_from_directory(
    dataset_path,
    image_size=(224, 224),
    batch_size=16,
    validation_split=0.2,
    subset="training",
    seed=42
)

validation_data = tf.keras.utils.image_dataset_from_directory(
    dataset_path,
    image_size=(224, 224),
    batch_size=16,
    validation_split=0.2,
    subset="validation",
    seed=42
)

# Get class names
class_names = train_data.class_names
print("Classes:", class_names)

# Build AI model
model = models.Sequential([
    layers.Input(shape=(224, 224, 3)),

    # Data Augmentation
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.03),
    layers.RandomZoom(0.05),

    # Normalize images
    layers.Rescaling(1.0 / 255),

    layers.Conv2D(32, (3, 3), activation="relu"),
    layers.MaxPooling2D(),

    layers.Conv2D(64, (3, 3), activation="relu"),
    layers.MaxPooling2D(),

    layers.Conv2D(128, (3, 3), activation="relu"),
    layers.MaxPooling2D(),

    layers.Flatten(),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.3),
    layers.Dense(len(class_names), activation="softmax")
])
# Compile model
model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# Train model
# Stop training when validation loss stops improving
early_stop = tf.keras.callbacks.EarlyStopping(
    monitor="val_loss",
    patience=4,
    restore_best_weights=True
)
history = model.fit(
    train_data,
    validation_data=validation_data,
    epochs=20,
callbacks=[early_stop]
)

# Save model
Path("models").mkdir(exist_ok=True)

model.save("models/tomato_disease_model.keras")

print("Training completed successfully!")
