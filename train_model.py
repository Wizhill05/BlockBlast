from PIL import Image
import os
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models  # type: ignore
import matplotlib.pyplot as plt
import ssmanager


def load_dataset(data_dir="Data"):
    """
    Load images from Data directory where each subdirectory is a class
    Returns images and their labels
    """
    images = []
    labels = []
    label_map = {}

    # Get all class directories
    class_dirs = [
        d for d in os.listdir(data_dir) if os.path.isdir(os.path.join(data_dir, d))
    ]

    # Create label mapping
    for i, class_name in enumerate(sorted(class_dirs)):
        label_map[class_name] = i

    # Load images from each class
    for class_name in class_dirs:
        class_path = os.path.join(data_dir, class_name)
        class_label = label_map[class_name]

        for img_name in os.listdir(class_path):
            img_path = os.path.join(class_path, img_name)
            try:
                # Load and convert image to black and white
                img = Image.open(img_path).convert("L")  # Convert to grayscale
                img = img.resize((50, 50))  # Resize to 50x50

                # Convert to numpy array and normalize
                img_array = np.array(img) / 255.0

                images.append(img_array)
                labels.append(class_label)
            except Exception as e:
                print(f"Error loading {img_path}: {e}")

    return np.array(images), np.array(labels), label_map


def create_model(num_classes):
    """
    Create a CNN model with specific edge detection filters
    """
    # Define edge detection filters
    vertical_edge = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]]).reshape(3, 3, 1, 1)

    horizontal_edge = np.array([[1, 1, 1], [0, 0, 0], [-1, -1, -1]]).reshape(3, 3, 1, 1)

    # Create model
    model = models.Sequential(
        [
            # Input layer
            layers.Input(shape=(50, 50, 1)),
            # First conv layer with predefined edge detection filters
            layers.Conv2D(2, (3, 3), padding="same", use_bias=False),
            layers.BatchNormalization(),
            layers.ReLU(),
            layers.MaxPooling2D((2, 2)),
            # Additional conv layers
            layers.Conv2D(32, (3, 3), padding="same", activation="relu"),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), padding="same", activation="relu"),
            layers.MaxPooling2D((2, 2)),
            # Dense layers
            layers.Flatten(),
            layers.Dense(128, activation="relu"),
            layers.Dropout(0.5),
            layers.Dense(num_classes, activation="softmax"),
        ]
    )

    # Set the weights of the first conv layer to our edge detection filters
    first_conv = model.layers[0]
    weights = np.zeros(first_conv.get_weights()[0].shape)
    weights[:, :, 0, 0] = vertical_edge[:, :, 0, 0]
    weights[:, :, 0, 1] = horizontal_edge[:, :, 0, 0]
    first_conv.set_weights([weights])
    first_conv.trainable = False  # Lock the edge detection filters

    return model


def train(data_dir="Data"):
    """
    Train the CNN model on the block pattern dataset
    """
    # Load and preprocess the dataset
    print("Loading dataset...")
    images, labels, label_map = load_dataset(data_dir)

    # Reshape images for CNN input (add channel dimension)
    images = images.reshape(-1, 50, 50, 1)

    # Convert labels to one-hot encoding
    num_classes = len(label_map)
    labels = tf.keras.utils.to_categorical(labels, num_classes)

    # Split dataset into train and validation sets
    from sklearn.model_selection import train_test_split

    X_train, X_val, y_train, y_val = train_test_split(
        images, labels, test_size=0.1, random_state=42
    )

    # Create and compile the model
    print("Creating model...")
    model = create_model(num_classes)
    model.compile(
        optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"]
    )

    # Train the model
    print("Training model...")
    history = model.fit(
        X_train,
        y_train,
        epochs=100,
        batch_size=32,
        validation_data=(X_val, y_val),
        callbacks=[
            tf.keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True)
        ],
    )

    # Plot training history
    plt.figure(figsize=(12, 4))

    plt.subplot(1, 2, 1)
    plt.plot(history.history["accuracy"], label="Training Accuracy")
    plt.plot(history.history["val_accuracy"], label="Validation Accuracy")
    plt.title("Model Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.legend()

    plt.subplot(1, 2, 2)
    plt.plot(history.history["loss"], label="Training Loss")
    plt.plot(history.history["val_loss"], label="Validation Loss")
    plt.title("Model Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.legend()

    plt.tight_layout()
    plt.savefig("training_history.png")

    # Save the model
    model.save("block_pattern_model.keras")

    # Save the label mapping
    import json

    with open("label_map.json", "w") as f:
        json.dump(label_map, f)

    print("\nTraining complete!")
    print(f"Number of classes: {len(label_map)}")

    return model, label_map, history


def predict_images(
    images, model_path="block_pattern_model.keras", label_map_path="label_map.json"
):
    """
    Predict patterns for a tuple/list of images
    Args:
        images: Tuple/list of PIL Images or numpy arrays
        model_path: Path to the saved model
        label_map_path: Path to the saved label mapping
    Returns:
        List of predicted class names
    """
    # Load the model
    model = tf.keras.models.load_model(model_path)

    # Load the label mapping
    import json

    with open(label_map_path, "r") as f:
        label_map = json.load(f)

    # Create reverse mapping (index to class name)
    idx_to_class = {v: k for k, v in label_map.items()}

    # Preprocess images
    processed_images = []
    for img in images:
        if isinstance(img, np.ndarray):
            # If already numpy array, ensure it's grayscale and normalized
            if len(img.shape) > 2:
                img = img.mean(axis=2)  # Convert to grayscale if RGB
            img_array = img.astype(float) / 255.0
        else:
            # If PIL Image, convert to grayscale and normalize
            img = img.convert("L")
            img = img.resize((50, 50))
            img_array = np.array(img, dtype=float) / 255.0

        # Ensure correct shape
        if img_array.shape != (50, 50):
            img_array = img_array.resize((50, 50))

        processed_images.append(img_array)

    # Convert to numpy array and reshape for model input
    X = np.array(processed_images).reshape(-1, 50, 50, 1)

    # Get predictions
    predictions = model.predict(X)
    predicted_classes = predictions.argmax(axis=1)

    # Convert to class names
    results = [idx_to_class[idx] for idx in predicted_classes]

    return results


if __name__ == "__main__":
    pass
    img = ssmanager.get_adb_screenshot()
    shapearr = ssmanager.shapes(img)
    print(predict_images((shapearr)))

    # Train the model
    model, label_map, history = train()
    # img = Image.open("screenshots\done\BPKMsXabsQ.png")
