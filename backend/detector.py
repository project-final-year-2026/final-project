"""
YOLOv8 Object Detection Worker Process (LONG-RUNNING)
Persistent subprocess with unbuffered I/O for Windows stability
Loads model ONCE and stays alive for frame processing

PyTorch/Windows safety: Must set environment vars BEFORE importing anything
"""

import os
# FIX 1: TORCH SAFE MODE - MANDATORY for Windows PyTorch stability
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ['PYTHONWARNINGS'] = 'ignore'

import json
import sys
import base64
import warnings
import traceback

# Suppress warnings
warnings.filterwarnings('ignore')

# FIX 3: Move heavy imports to top-level (once, at startup) - NOT inside functions
import cv2
import numpy as np
from ultralytics import YOLO

# Global detector - LOADED ONCE at startup
detector_model = None
detector_initialized = False
camera = None  # LAZY INIT - do NOT open at import time

def load_detector():
    """Load YOLOv8 model from pre-downloaded location"""
    global detector_model
    
    try:
        sys.stderr.write("[INIT] Loading YOLOv8n from pre-downloaded model...\n")
        sys.stderr.flush()
        
        # FIX 2: Use pre-downloaded model path, not runtime download
        model_path = os.path.expanduser("~/.ultralytics/yolov8n.pt")
        
        if not os.path.exists(model_path):
            sys.stderr.write("[ERROR] Model not found at ~/.ultralytics/yolov8n.pt\n")
            sys.stderr.write("[ERROR] Please run: python -c \"from ultralytics import YOLO; YOLO('yolov8n.pt')\"\n")
            sys.stderr.flush()
            return False
        
        sys.stderr.write(f"[LOAD] Using pre-downloaded model: {model_path}\n")
        sys.stderr.flush()
        
        detector_model = YOLO(model_path)
        
        # Warmup the model
        dummy_frame = np.zeros((640, 640, 3), dtype=np.uint8)
        _ = detector_model(dummy_frame, verbose=False)
        
        sys.stderr.write("[OK] YOLOv8n model loaded successfully!\n")
        sys.stderr.flush()
        return True
        
    except Exception as e:
        sys.stderr.write(f"[ERROR] Load failed: {e}\n")
        sys.stderr.flush()
        sys.stderr.write(f"[TRACE] {traceback.format_exc()}\n")
        sys.stderr.flush()
        return False

def init_camera():
    """LAZY INIT: Open camera only when needed (not at import time)"""
    global camera
    
    try:
        if camera is None:
            sys.stderr.write("[CAMERA] Opening camera...\n")
            sys.stderr.flush()
            
            camera = cv2.VideoCapture(0)
            if not camera.isOpened():
                sys.stderr.write("[ERROR] Camera failed to open\n")
                sys.stderr.flush()
                camera = None
                return False
            
            sys.stderr.write("[OK] Camera opened\n")
            sys.stderr.flush()
        
        return True
    except Exception as e:
        sys.stderr.write(f"[ERROR] Camera init failed: {e}\n")
        sys.stderr.flush()
        camera = None
        return False

def detect_objects(frame_data_b64):
    """Perform object detection on frame"""
    global detector_model
    
    try:
        if not detector_model:
            return []
        
        # Decode frame
        frame_bytes = base64.b64decode(frame_data_b64)
        nparr = np.frombuffer(frame_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return []
        
        # Run YOLOv8 inference - optimized for speed
        # imgsz=256 for much faster processing (ultra-fast)
        # conf=0.3 to detect all objects, half=False for stability
        results = detector_model(frame, verbose=False, conf=0.3, imgsz=256, half=False)
        
        detections = []
        
        # Process results
        if len(results) > 0:
            result = results[0]
            
            # Get boxes and class names
            boxes = result.boxes
            class_names = result.names  # Dict of {id: name}
            
            for box in boxes:
                # Extract detection data
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                class_name = class_names[class_id]
                
                # Get bounding box coordinates (normalized to [0, 1])
                x1, y1, x2, y2 = box.xyxy[0]
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                
                # Convert to [x, y, width, height] format
                w = x2 - x1
                h = y2 - y1
                
                detections.append({
                    'class': class_name,
                    'confidence': round(confidence, 2),
                    'class_id': class_id,
                    'bbox': [x1, y1, w, h]
                })
        
        # Return all detections (up to 15) - don't filter duplicates
        # This allows multiple objects of same type (e.g., 2 people)
        return detections[:15]
        
    except Exception as e:
        sys.stderr.write(f"[ERROR] Detection failed: {e}\n")
        sys.stderr.flush()
        return []

def main():
    """Main detector process loop - PERSISTENT LONG-RUNNING WORKER"""
    
    global detector_model, detector_initialized
    
    # Load detector ONCE at startup
    sys.stderr.write("[INIT] Loading YOLOv8m model (one-time)...\n")
    sys.stderr.flush()
    
    if not load_detector():
        sys.stderr.write("[FATAL] Failed to load YOLOv8 - exiting\n")
        sys.stderr.flush()
        sys.exit(1)
    
    detector_initialized = True
    sys.stderr.write("[OK] YOLOv8m loaded successfully!\n")
    sys.stderr.flush()
    
    # Signal ready to Flask
    print("[READY]", flush=True)
    sys.stderr.write("[INIT] Detector ready, waiting for frame requests...\n")
    sys.stderr.flush()
    
    frame_count = 0
    
    # MAIN LOOP - stays alive processing frames
    try:
        while True:
            try:
                # Read frame request from stdin
                line = sys.stdin.readline()
                if not line:
                    # stdin closed - exit gracefully
                    sys.stderr.write("[SHUTDOWN] stdin closed, exiting\n")
                    sys.stderr.flush()
                    break
                
                frame_count += 1
                
                # Parse request
                try:
                    data = json.loads(line.strip())
                except json.JSONDecodeError as e:
                    sys.stderr.write(f"[ERROR] Frame {frame_count}: invalid JSON\n")
                    sys.stderr.flush()
                    print(json.dumps({'detections': [], 'count': 0, 'error': 'json_parse'}), flush=True)
                    continue
                
                frame_b64 = data.get('frame', '')
                
                if not frame_b64:
                    print(json.dumps({'detections': [], 'count': 0}), flush=True)
                    continue
                
                # Perform detection
                try:
                    detections = detect_objects(frame_b64)
                except Exception as detect_error:
                    sys.stderr.write(f"[ERROR] Frame {frame_count}: detection failed: {detect_error}\n")
                    sys.stderr.flush()
                    print(json.dumps({'detections': [], 'count': 0, 'error': 'detection_failed'}), flush=True)
                    continue
                
                # Log progress
                if frame_count % 10 == 0:
                    sys.stderr.write(f"[PROGRESS] Processed {frame_count} frames\n")
                    sys.stderr.flush()
                
                # Send response back to Flask
                result = {
                    'detections': detections,
                    'count': len(detections),
                    'frame_id': frame_count
                }
                print(json.dumps(result), flush=True)
                
            except KeyboardInterrupt:
                sys.stderr.write("[SHUTDOWN] Keyboard interrupt\n")
                sys.stderr.flush()
                break
            except Exception as e:
                sys.stderr.write(f"[ERROR] Frame {frame_count}: {e}\n")
                sys.stderr.flush()
                import traceback
                sys.stderr.write(traceback.format_exc() + "\n")
                sys.stderr.flush()
                # Try to respond with error but keep loop alive
                try:
                    print(json.dumps({'detections': [], 'count': 0, 'error': str(e)}), flush=True)
                except:
                    pass
    
    except Exception as fatal_error:
        sys.stderr.write(f"[FATAL] Main loop error: {fatal_error}\n")
        sys.stderr.flush()
        import traceback
        sys.stderr.write(traceback.format_exc() + "\n")
        sys.stderr.flush()
        sys.exit(1)

if __name__ == '__main__':
    main()


