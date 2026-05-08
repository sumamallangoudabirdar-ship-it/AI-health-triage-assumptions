import tensorflow as tf
from tensorflow.keras import layers, models
import os

def create_and_save_model():
    """
    Creates a simple CNN model for visual triage and saves it.
    In a real scenario, you would train this on a dataset of medical images.
    """
    print("Initializing model creation...")
    
    model = models.Sequential([
        layers.Input(shape=(224, 224, 3)),
        layers.Conv2D(32, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.Conv2D(64, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.Conv2D(128, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.Flatten(),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(3, activation='softmax') # 3 classes: RED, YELLOW, GREEN
    ])

    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])

    # Save the untrained/initialized model
    # Note: In production, you'd run model.fit() here
    model_path = os.path.join(os.path.dirname(__file__), 'model.h5')
    model.save(model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    create_and_save_model()
