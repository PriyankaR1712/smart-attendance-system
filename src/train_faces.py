import os
import cv2
import numpy as np

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
MODELS_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODELS_DIR, "face_model.xml")

# Haarcascade for face detection (comes with OpenCV)
FACE_CASCADE_PATH = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")


def load_images_and_labels():
    """Load face images and corresponding labels (student_ids) from dataset folder."""
    face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)

    face_images = []
    labels = []

    if not os.path.exists(DATASET_DIR):
        print("❌ Dataset folder does not exist. Run capture_faces.py first.")
        return [], []

    # Loop over each student folder (named by student_id)
    for folder_name in os.listdir(DATASET_DIR):
        folder_path = os.path.join(DATASET_DIR, folder_name)

        if not os.path.isdir(folder_path):
            continue

        # student_id should be the folder name (e.g., "1", "2", ...)
        try:
            label = int(folder_name)
        except ValueError:
            print(f"⚠️ Skipping folder {folder_name} (not a valid student_id)")
            continue

        # Loop through images in this folder
        for img_name in os.listdir(folder_path):
            if not img_name.lower().endswith((".jpg", ".jpeg", ".png")):
                continue

            img_path = os.path.join(folder_path, img_name)

            # Read image
            img = cv2.imread(img_path)
            if img is None:
                print(f"⚠️ Could not read image: {img_path}")
                continue

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Detect faces in the image
            faces_rects = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(100, 100)
            )

            # For each detected face, crop and store
            for (x, y, w, h) in faces_rects:
                face_roi = gray[y:y + h, x:x + w]
                face_images.append(face_roi)
                labels.append(label)

    return face_images, labels


def train_and_save_model():
    # Create models directory if not exists
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        print(f"📁 Created models folder at: {MODELS_DIR}")

    print("📂 Loading images from dataset...")
    faces, labels = load_images_and_labels()

    if len(faces) == 0:
        print("❌ No faces found in dataset. Make sure images are captured properly.")
        return

    print(f"✅ Loaded {len(faces)} face samples from dataset.")
    print("🧠 Training LBPH face recognizer...")

    # Create LBPH recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()

    # Train the model
    recognizer.train(faces, np.array(labels))

    # Save the trained model
    recognizer.write(MODEL_PATH)
    print(f"✅ Model trained and saved at: {MODEL_PATH}")


if __name__ == "__main__":
    train_and_save_model()
