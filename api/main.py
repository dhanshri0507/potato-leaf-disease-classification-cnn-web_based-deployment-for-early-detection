from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import numpy as np
from io import BytesIO
from PIL import Image
import tensorflow as tf
import os

def focal_loss(gamma=2.0, alpha=0.25):
    def focal_loss_fixed(y_true, y_pred):
        y_pred = tf.clip_by_value(y_pred, 1e-7, 1.0 - 1e-7)
        cross_entropy = -y_true * tf.math.log(y_pred)
        p_t = y_true * y_pred + (1 - y_true) * (1 - y_pred)
        focal_weight = tf.pow(1 - p_t, gamma)
        alpha_weight = y_true * alpha + (1 - y_true) * (1 - alpha)
        focal_loss = alpha_weight * focal_weight * cross_entropy
        return tf.reduce_mean(focal_loss)
    return focal_loss_fixed

focal_loss_fixed = focal_loss()  # <-- Add this line

app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost",
    "http://127.0.0.1"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get the absolute path to the model file
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
model_path = os.path.join(parent_dir, 'PLDC_ECNN', 'final_model.keras')


try:
    # Load model using TensorFlow (Keras)
    MODEL = tf.keras.models.load_model(model_path, custom_objects={'focal_loss_fixed': focal_loss_fixed})
    print(f"Model loaded successfully from: {model_path }")
except Exception as e:
    print(f"Error loading model: {str(e)}")
    raise

class_names = ['Potato___Early_blight', 'Potato___Late_blight', 'Potato___healthy']

@app.get("/ping")
async def ping():
    return {"message": "Hello, I am alive!"}

def read_file_as_image(data) -> np.ndarray:
    try:
        image = Image.open(BytesIO(data))
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        # Resize image to match model's expected input size
        image = image.resize((256, 256))  # Adjust size according to your model's requirements
        return np.array(image)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing image: {str(e)}")

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")

        # Read and process image
        contents = await file.read()
        image = read_file_as_image(contents)
        
        # Prepare image batch
        img_batch = np.expand_dims(image, axis=0)
        
        # Normalize image
        img_batch = img_batch.astype('float32') / 255.0
        
        # Make prediction
        predictions = MODEL.predict(img_batch)
        predicted_class = class_names[np.argmax(predictions[0])]
        confidence = float(np.max(predictions[0]))
        
        print(f"Prediction: {predicted_class}, Confidence: {confidence}")
        
        return {
            "class": predicted_class,
            "confidence": confidence
        }
    except Exception as e:
        print(f"Error during prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host='localhost', port=8000)