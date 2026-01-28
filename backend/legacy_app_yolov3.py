"""
AI-Powered Assistive System for Visually Impaired - Backend
Flask application with YOLOv3 real-time object detection

Author: Final Year Engineering Student
Date: 2026
Purpose: Real-time object detection with audio feedback for accessibility
"""

import warnings
import os
import sys

# Suppress NumPy warnings on Windows (MINGW-W64 build issues)
warnings.filterwarnings('ignore', category=RuntimeWarning)
os.environ['PYTHONWARNINGS'] = 'ignore'

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import time
from threading import Thread
from collections import defaultdict
from config import Config

# Try importing cv2 and numpy, fallback to demo mode if they fail
try:
    import cv2
    import numpy as np
    HAS_OPENCV = True
except Exception as e:
    HAS_OPENCV = False
    print(f"[WARNING] OpenCV/NumPy import failed: {e}")
    print("[INFO] Running in DEMO MODE with simulated detections")
    # Create mock objects for cv2 and np if needed
    class MockCV2:
        dnn = None
    class MockNumPy:
        pass
    cv2 = MockCV2()
    np = MockNumPy()

app = Flask(__name__, 
            template_folder='../frontend', 
            static_folder='../frontend/static')
CORS(app)

# Load YOLOv3 configuration
class YOLODetector:
    """
    YOLOv3 Object Detection Class
    Loads pre-trained weights and performs inference
    """
    def __init__(self):
        self.config = Config()
        self.net = None
        self.layer_names = None
        self.output_layers = None
        self.classes = []
        self.class_colors = {}
        self.load_model()
    
    def load_model(self):
        """
        Load YOLOv3 pre-trained model and weights
        Uses MS COCO dataset classes
        """
        try:
            # Always start in demo mode if OpenCV is not available
            if not HAS_OPENCV:
                print("[INFO] OpenCV not available, using DEMO MODE")
                # Load class names from COCO dataset
                with open(self.config.COCO_NAMES_PATH, 'r') as f:
                    self.classes = [line.strip() for line in f.readlines()]
                
                # Generate colors manually for demo
                self.class_colors = {
                    i: (
                        int((i * 73) % 256),
                        int((i * 149) % 256),
                        int((i * 227) % 256)
                    )
                    for i in range(len(self.classes))
                }
                
                print("[INFO] Classes loaded (DEMO MODE)")
                self.net = None  # Mark as demo mode
                return True
            
            # Check if weights file exists
            if not os.path.exists(self.config.WEIGHTS_PATH):
                print(f"[WARNING] YOLOv3 weights file not found at {self.config.WEIGHTS_PATH}")
                print("[INFO] Using demonstration mode (simulated detections)")
                print("[INFO] Download weights from: https://pjreddie.com/media/files/yolov3.weights")
                
                # Load class names from COCO dataset (still load these)
                with open(self.config.COCO_NAMES_PATH, 'r') as f:
                    self.classes = [line.strip() for line in f.readlines()]
                
                # Generate random colors for classes
                import random
                random.seed(42)
                self.class_colors = {
                    i: (
                        random.randint(50, 255),
                        random.randint(50, 255),
                        random.randint(50, 255)
                    )
                    for i in range(len(self.classes))
                }
                
                print("[INFO] Classes loaded successfully (DEMO MODE)")
                self.net = None  # Mark as demo mode
                return True
            
            # Load pre-trained YOLOv3 model
            self.net = cv2.dnn.readNet(
                self.config.WEIGHTS_PATH,
                self.config.CONFIG_PATH
            )
            
            # Load class names from COCO dataset
            with open(self.config.COCO_NAMES_PATH, 'r') as f:
                self.classes = [line.strip() for line in f.readlines()]
            
            # Get output layer names
            self.layer_names = self.net.getLayerNames()
            self.output_layers = [
                self.layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()
            ]
            
            # Generate random colors for classes
            import random
            random.seed(42)
            self.class_colors = {
                i: (
                    random.randint(50, 255),
                    random.randint(50, 255),
                    random.randint(50, 255)
                )
                for i in range(len(self.classes))
            }
            
            print("[INFO] YOLOv3 model loaded successfully")
            return True
            
        except Exception as e:
            print(f"[ERROR] Loading YOLOv3 model failed: {str(e)}")
            print("[INFO] Falling back to DEMO MODE")
            
            # Fallback: load just classes for demo mode
            try:
                with open(self.config.COCO_NAMES_PATH, 'r') as f:
                    self.classes = [line.strip() for line in f.readlines()]
                import random
                random.seed(42)
                self.class_colors = {
                    i: (
                        random.randint(50, 255),
                        random.randint(50, 255),
                        random.randint(50, 255)
                    )
                    for i in range(len(self.classes))
                }
                self.net = None
                return True
            except:
                return False
    
    def detect_objects(self, frame, confidence_threshold=0.5, nms_threshold=0.4):
        """
        Detect objects in a frame using YOLOv3
        
        Args:
            frame: Input image/frame
            confidence_threshold: Minimum confidence for detection
            nms_threshold: Non-Maximum Suppression threshold
            
        Returns:
            detections: List of detected objects with confidence scores
            annotated_frame: Frame with bounding boxes
        """
        height, width, channels = frame.shape
        annotated_frame = frame.copy()
        detections = []
        
        # If model not loaded (demo mode), return simulated detections
        if self.net is None:
            # Demo mode - simulate some detections for testing UI
            demo_detections = [
                {'class': 'person', 'confidence': 0.92, 'box': {'x': 50, 'y': 80, 'width': 150, 'height': 250}},
                {'class': 'cup', 'confidence': 0.87, 'box': {'x': 250, 'y': 150, 'width': 100, 'height': 120}},
                {'class': 'table', 'confidence': 0.81, 'box': {'x': 100, 'y': 300, 'width': 300, 'height': 100}},
            ]
            
            # Draw demo bounding boxes on frame
            for detection in demo_detections:
                box = detection['box']
                x, y, w, h = box['x'], box['y'], box['width'], box['height']
                confidence = detection['confidence']
                class_name = detection['class']
                
                color = self.class_colors.get(self.classes.index(class_name), (0, 255, 0)) if class_name in self.classes else (0, 255, 0)
                cv2.rectangle(annotated_frame, (x, y), (x + w, y + h), color, 2)
                label = f"{class_name}: {confidence:.2f}"
                cv2.putText(annotated_frame, label, (x, y - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                if confidence >= confidence_threshold:
                    detections.append(detection)
            
            return detections, annotated_frame
        
        # Prepare input for YOLO
        blob = cv2.dnn.blobFromImage(
            frame, 
            0.00392,  # Scale factor
            (416, 416),  # Input size
            (0, 0, 0),  # Mean subtraction
            True,  # RGB conversion
            crop=False
        )
        
        # Forward pass
        self.net.setInput(blob)
        outs = self.net.forward(self.output_layers)
        
        # Process detections
        class_ids = []
        confidences = []
        boxes = []
        
        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                
                # Filter by confidence threshold
                if confidence > confidence_threshold:
                    # Get bounding box coordinates
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    
                    x = center_x - w // 2
                    y = center_y - h // 2
                    
                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)
        
        # Apply Non-Maximum Suppression
        indices = cv2.dnn.NMSBoxes(
            boxes, 
            confidences, 
            confidence_threshold, 
            nms_threshold
        )
        
        # Create annotated frame
        annotated_frame = frame.copy()
        
        # Draw bounding boxes and labels
        if len(indices) > 0:
            for i in indices.flatten():
                x, y, w, h = boxes[i]
                class_id = class_ids[i]
                confidence = confidences[i]
                
                # Draw rectangle
                color = self.class_colors[class_id]
                cv2.rectangle(annotated_frame, (x, y), (x + w, y + h), color, 2)
                
                # Draw label
                label = f"{self.classes[class_id]}: {confidence:.2f}"
                cv2.putText(
                    annotated_frame, 
                    label, 
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    0.5, 
                    color, 
                    2
                )
                
                # Store detection information
                detections.append({
                    'class': self.classes[class_id],
                    'confidence': round(float(confidence), 3),
                    'box': {
                        'x': int(x),
                        'y': int(y),
                        'width': int(w),
                        'height': int(h)
                    }
                })
        
        return detections, annotated_frame


# Initialize detector (lazy - will be created on first use)
detector = None

def get_detector():
    """Get or create the detector instance"""
    global detector
    if detector is None:
        detector = YOLODetector()
    return detector

# Global variables for performance metrics
detection_stats = {
    'total_frames': 0,
    'total_detections': 0,
    'avg_inference_time': 0,
    'fps': 0,
    'frame_times': []
}


@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')


@app.route('/api/detect', methods=['POST'])
def detect():
    """
    API endpoint for object detection
    Receives frame data (base64 encoded image)
    Returns detected objects in JSON format
    """
    try:
        # Get image data from request
        data = request.get_json()
        
        if 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400
        
        # Decode base64 image
        import base64
        image_data = base64.b64decode(data['image'].split(',')[1])
        nparr = np.frombuffer(image_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return jsonify({'error': 'Invalid image data'}), 400
        
        # Measure inference time
        start_time = time.time()
        
        # Perform detection
        detections, annotated_frame = get_detector().detect_objects(frame)
        
        inference_time = time.time() - start_time
        
        # Update statistics
        detection_stats['total_frames'] += 1
        detection_stats['total_detections'] += len(detections)
        detection_stats['frame_times'].append(inference_time)
        
        # Keep only last 30 frame times for FPS calculation
        if len(detection_stats['frame_times']) > 30:
            detection_stats['frame_times'].pop(0)
        
        # Calculate metrics
        detection_stats['avg_inference_time'] = np.mean(detection_stats['frame_times'])
        detection_stats['fps'] = 1.0 / detection_stats['avg_inference_time']
        
        # Encode annotated frame
        _, buffer = cv2.imencode('.jpg', annotated_frame)
        annotated_image = base64.b64encode(buffer).decode()
        
        return jsonify({
            'success': True,
            'detections': detections,
            'annotated_image': f'data:image/jpeg;base64,{annotated_image}',
            'inference_time': round(inference_time * 1000, 2),  # milliseconds
            'fps': round(detection_stats['fps'], 2),
            'total_objects': len(detections)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get current detection statistics"""
    return jsonify({
        'total_frames': detection_stats['total_frames'],
        'total_detections': detection_stats['total_detections'],
        'avg_inference_time': round(detection_stats['avg_inference_time'] * 1000, 2),
        'fps': round(detection_stats['fps'], 2),
        'classes_detected': list(set([
            d['class'] for detections in [] for d in detections
        ]))
    })


@app.route('/api/classes', methods=['GET'])
def get_classes():
    """Get list of all detectable classes"""
    det = get_detector()
    return jsonify({
        'total_classes': len(det.classes),
        'classes': det.classes
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    det = get_detector()
    model_loaded = det.net is not None
    return jsonify({
        'status': 'healthy' if model_loaded else 'error',
        'model_loaded': model_loaded,
        'total_frames_processed': detection_stats['total_frames']
    })


@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files"""
    return send_from_directory('../frontend/static', filename)


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    """
    Main entry point for the Flask application
    Runs on localhost:5000 with debug mode enabled
    """
    print("\n" + "="*60)
    print("AI-Powered Assistive System - Backend Server")
    print("="*60)
    print("Server starting at http://localhost:5000")
    print("Press CTRL+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
