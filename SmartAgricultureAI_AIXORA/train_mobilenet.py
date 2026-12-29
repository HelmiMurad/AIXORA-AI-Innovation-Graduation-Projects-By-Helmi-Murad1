import tensorflow as tf
from tensorflow.keras import layers, models
from pathlib import Path

# Dataset path
dataset_path = Path("dataset/tomato_color")

# Load training data
train_data = tf.keras.utils.image_dataset_from_directory(
    dataset_path,
    image_size=(224, 224),
    batch_size=16,
    validation_split=0.2,
    subset="training",
    seed=42
)

# Load validation data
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

# Load MobileNetV2
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet"
)

# Freeze pretrained layers
base_model.trainable = False

# Build model
model = models.Sequential([
    layers.Input(shape=(224, 224, 3)),

    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.03),
    layers.RandomZoom(0.05),

    layers.Rescaling(1.0 / 127.5, offset=-1),

    base_model,

    layers.GlobalAveragePooling2D(),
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

# Early stopping
early_stop = tf.keras.callbacks.EarlyStopping(
    monitor="val_loss",
    patience=4,
    restore_best_weights=True
)

# Train model
history = model.fit(
    train_data,
    validation_data=validation_data,
    epochs=15,
    callbacks=[early_stop]
)

# Save model
Path("models").mkdir(exist_ok=True)

model.save("models/tomato_mobilenet_model.keras")

