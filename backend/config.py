"""
Configuration file for YOLOv3 Object Detection System
Manages paths to model files, weights, and class definitions
"""

import os

class Config:
    """Configuration class for the application"""
    
    # Base directory
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_DIR = os.path.dirname(BASE_DIR)
    
    # YOLOv3 Model Configuration
    # Download from: https://pjreddie.com/darknet/yolo/
    
    # Weights file (237 MB) - YOLOv3 weights trained on MS COCO
    WEIGHTS_PATH = os.path.join(
        PROJECT_DIR, 
        'models', 
        'yolov3.weights'
    )
    
    # Configuration file
    CONFIG_PATH = os.path.join(
        PROJECT_DIR, 
        'models', 
        'yolov3.cfg'
    )
    
    # COCO dataset class names (80 classes)
    COCO_NAMES_PATH = os.path.join(
        PROJECT_DIR, 
        'models', 
        'coco.names'
    )
    
    # Flask Configuration
    SECRET_KEY = 'your-secret-key-change-in-production'
    JSON_SORT_KEYS = False
    
    # Detection Configuration
    CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for detection
    NMS_THRESHOLD = 0.4  # Non-Maximum Suppression threshold
    
    # Camera Configuration
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    CAMERA_FPS = 30
    
    # YOLO Network Configuration
    INPUT_SIZE = 416  # YOLO input size
    SCALE_FACTOR = 0.00392  # 1/255
    
    # Audio Configuration
    AUDIO_ENABLED = True  # Enable text-to-speech
    ANNOUNCEMENT_DELAY = 2  # Seconds between announcements
    
    @staticmethod
    def verify_model_files():
        """
        Verify that all required model files exist
        Returns: True if all files exist, False otherwise
        """
        files_to_check = [
            Config.WEIGHTS_PATH,
            Config.CONFIG_PATH,
            Config.COCO_NAMES_PATH
        ]
        
        missing_files = [f for f in files_to_check if not os.path.exists(f)]
        
        if missing_files:
            print("Missing files:")
            for f in missing_files:
                print(f"  - {f}")
            return False
        
        return True


# Create directories if they don't exist
os.makedirs(Config.BASE_DIR, exist_ok=True)
os.makedirs(os.path.join(Config.PROJECT_DIR, 'models'), exist_ok=True)
