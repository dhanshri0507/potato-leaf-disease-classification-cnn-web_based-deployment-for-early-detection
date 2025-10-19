import os
import numpy as np
import matplotlib.pyplot as plt
from tensorflow.keras.preprocessing.image import ImageDataGenerator

def load_data(dataset_dir):
    """Load and preprocess data using ImageDataGenerator (matching improved model)"""
    print(f"Loading data from: {dataset_dir}")
    print(f"Current working directory: {os.getcwd()}")
    
    if not os.path.exists(dataset_dir):
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")
    
    IMG_SIZE = (256, 256)
    BATCH_SIZE = 16
    
    # Improved model uses only rescale for validation, and strong augmentation for training
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=30,
        width_shift_range=0.3,
        height_shift_range=0.3,
        horizontal_flip=True,
        vertical_flip=True,
        zoom_range=0.2,
        brightness_range=[0.8, 1.2],
        shear_range=0.2,
        fill_mode='nearest',
        validation_split=0.2
    )
    val_datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=0.2
    )
    
    # Load training data
    train_generator = train_datagen.flow_from_directory(
        dataset_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='training',
        shuffle=False
    )
    
    # Load validation data
    val_generator = val_datagen.flow_from_directory(
        dataset_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='validation',
        shuffle=False
    )
    
    return train_generator, val_generator

def plot_class_distribution(generator, title, save_path):
    """Plot distribution of samples across classes"""
    class_counts = np.bincount(generator.classes)
    class_names = list(generator.class_indices.keys())
    
    plt.figure(figsize=(10, 6))
    plt.bar(range(len(class_names)), class_counts)
    plt.title(title)
    plt.xticks(range(len(class_names)), class_names, rotation=45)
    plt.ylabel('Number of Samples')
    plt.tight_layout()
    plt.savefig(save_path)
    plt.show()
    plt.close()

def plot_sample_intensities(generator, title, save_path, num_samples=5):
    """Plot intensity distributions of sample images"""
    plt.figure(figsize=(12, 6))
    
    # Get some sample images
    images, _ = next(generator)
    for i in range(min(num_samples, len(images))):
        # Calculate average intensity across RGB channels
        intensity = np.mean(images[i], axis=2)
        plt.plot(np.mean(intensity, axis=0), label=f'Sample {i+1}')
    
    plt.title(title)
    plt.xlabel('Pixel Position (Width)')
    plt.ylabel('Average Intensity')
    plt.legend()
    plt.tight_layout()
    plt.savefig(save_path)
    plt.show()
    plt.close()

def plot_class_intensity_heatmap(generator, title, save_path):
    """Plot heatmap of average intensities per class"""
    class_names = list(generator.class_indices.keys())
    num_classes = len(class_names)
    avg_intensities = np.zeros((num_classes, 256))  # 256 is image width
    
    for i in range(num_classes):
        class_images = []
        for j in range(len(generator)):
            images, labels = generator[j]
            class_mask = np.argmax(labels, axis=1) == i
            if np.any(class_mask):
                class_images.append(images[class_mask])
        
        if class_images:
            class_images = np.concatenate(class_images, axis=0)
            # Calculate average intensity profile
            avg_intensities[i] = np.mean(np.mean(np.mean(class_images, axis=0), axis=1), axis=1)
    
    plt.figure(figsize=(12, 8))
    plt.imshow(avg_intensities, aspect='auto', cmap='viridis')
    plt.colorbar(label='Average Intensity')
    plt.title(title)
    plt.xlabel('Pixel Position (Width)')
    plt.yticks(range(len(class_names)), class_names)
    plt.ylabel('Class')
    plt.tight_layout()
    plt.savefig(save_path)
    plt.show()
    plt.close()

def main():
    try:
        # Set dataset directory
        dataset_dir = os.path.join('PLDC_ECNN', 'PlantVillage')
        
        # Load data
        train_generator, val_generator = load_data(dataset_dir)
        
        # Get class names
        class_names = list(train_generator.class_indices.keys())
        print(f"Found classes: {class_names}")
        
        # Create visualizations
        print("Creating class distribution plots...")
        plot_class_distribution(
            train_generator,
            'Training Data Class Distribution',
            'train_distribution.png'
        )
        plot_class_distribution(
            val_generator,
            'Validation Data Class Distribution',
            'val_distribution.png'
        )
        
        print("Creating sample intensity plots...")
        plot_sample_intensities(
            train_generator,
            'Training Sample Intensity Profiles',
            'train_intensities.png'
        )
        plot_sample_intensities(
            val_generator,
            'Validation Sample Intensity Profiles',
            'val_intensities.png'
        )
        
        print("Creating intensity heatmaps...")
        plot_class_intensity_heatmap(
            train_generator,
            'Training Data Class Intensity Patterns',
            'train_intensity_heatmap.png'
        )
        plot_class_intensity_heatmap(
            val_generator,
            'Validation Data Class Intensity Patterns',
            'val_intensity_heatmap.png'
        )
        
        print("Analysis completed successfully!")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        print(f"Current working directory: {os.getcwd()}")
        print(f"Dataset directory exists: {os.path.exists(dataset_dir)}")

if __name__ == "__main__":
    main() 