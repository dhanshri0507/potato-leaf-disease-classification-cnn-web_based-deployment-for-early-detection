## Potato Leaf Disease Classification (ECNN)

This folder contains the training assets, datasets, models, and notebook for the Potato Leaf Disease Classification project using an Enhanced CNN (ECNN).

### Folder Structure
- `PLDC_ECNN_Improved.ipynb` — end-to-end training and evaluation notebook
- `final_model.keras`, `best_model.keras`, `improved_best_model.keras` — saved Keras models
- `model_metadata_improved.json` — model metadata (name, classes, input shape)
- `PlantVillage/` — dataset directory (Potato: Early blight, Late blight, Healthy)
- `plots/` — generated plots and visualizations
- `covariance_plot.py` — example data pipeline/visualization script
- `requirements_improved.txt` — Python dependencies for training notebook

### Dataset
- Source: PlantVillage (Potato leaf images)
- Classes: `Potato___Early_blight`, `Potato___Late_blight`, `Potato___healthy`
- Typical split handled via `ImageDataGenerator(validation_split=0.2)` in the notebook.

### Environment Setup
Create a virtual environment and install training dependencies:

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements_improved.txt
```

Key packages: TensorFlow 2.x, scikit-learn, matplotlib, seaborn, numpy, Pillow, scipy, pandas.

### Model Architecture (ECNN)
- Input: 256×256×3
- Convolutional blocks: filters 32 → 64 → 128 → 256, kernel size 3×3, `padding='same'`
- Pooling: MaxPooling2D after each block
- Normalization: BatchNormalization after Conv/Dense layers
- Regularization: Dropout (0.25 in conv blocks, 0.5 in dense layers)
- Head: GlobalAveragePooling2D → Dense(512) → Dense(256) → Dense(3, softmax)

### Data Augmentation
Applied with Keras `ImageDataGenerator` on training set:
- Rescale 1./255
- Rotation ±30°
- Width/height shifts up to 0.3
- Horizontal and vertical flips
- Zoom up to 0.2
- Brightness range [0.8, 1.2]
- Shear 0.2
- Fill mode: `nearest`

Validation set uses only rescaling (no augmentation).

### Loss, Class Weights, and Optimization
- Loss: Focal Loss with γ=2.0 and α=0.25 (defined as `focal_loss_fixed`)
- Class Weights (computed from training distribution):
  - Early_blight ≈ 0.717, Late_blight ≈ 0.718, Healthy ≈ 4.708
- Optimizer: Adam with `learning_rate=0.001`
- Batch size: 16; Epochs: 50 (with early stopping)

### Training Controls (Callbacks)
- `ModelCheckpoint` — saves best model by validation accuracy
- `EarlyStopping` — `patience=10`, restores best weights
- `ReduceLROnPlateau` — factor 0.5, patience 5, min_lr 1e-7

To train (from the notebook):
1. Ensure `PlantVillage/` is present under this folder with class subdirectories.
2. Open `PLDC_ECNN_Improved.ipynb` and run cells in order.
3. Best model artifact will be saved as `improved_best_model.keras`.

### Inference (via Backend API)
The repository includes a FastAPI backend (`api/main.py`) that loads `final_model.keras` for inference.

Input preprocessing at inference:
- Convert to RGB if needed
- Resize to 256×256
- Normalize by dividing by 255.0

Example JSON response:
```json
{ "class": "Potato___Early_blight", "confidence": 0.9756 }
```

### Results and Evaluation
- Notebook computes accuracy/loss curves, confusion matrix, and classification report.
- See `plots/` and PNGs at repository root for metrics and diagnostics.

### Reproducing
1. Prepare environment (see Setup).
2. Place PlantVillage data under `PLDC_ECNN/PlantVillage/` with class folders.
3. Run `PLDC_ECNN_Improved.ipynb` to train; artifacts will be saved in this folder.
4. Start backend (from repo root):
   ```bash
   uvicorn api.main:app --host 0.0.0.0 --port 8000
   ```
5. Frontend (from `frontend/`): set `REACT_APP_API_URL` to `http://localhost:8000/predict` and run `npm start`.

### Limitations and Future Work
- No quantization/pruning/TFLite conversion included; consider PTQ/QAT for edge.
- Dataset primarily from PlantVillage; add field images and domain adaptation.
- Consider scalable serving (microservices, model registry, monitoring) for production.

### Citation
If you use this project, please cite the PlantVillage dataset and relevant literature on plant disease classification.


