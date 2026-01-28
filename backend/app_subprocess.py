"""
AI-Powered Assistive System - Production-Grade Flask App
Object Detection runs in isolated subprocess
Safe from NumPy/OpenCV crashes
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import subprocess
import json
import base64
import os
from datetime import datetime
import threading

app = Flask(__name__, 
            template_folder='../frontend', 
            static_folder='../frontend/static')
CORS(app)

# Global detector process - PERSISTENT, stays alive across all requests
detector_process = None
detector_lock = threading.Lock()
detector_ready = False

def init_detector_at_startup():
    """Called once when Flask app starts - initializes persistent detector process"""
    global detector_process, detector_ready
    
    if detector_process is not None and detector_process.poll() is None:
        return True  # Already running
    
    print("[INIT] Starting persistent detector subprocess...")
    
    try:
        import time
        
        # FIX 2: Use unbuffered mode (-u flag) for Windows stability
        # PROBLEM 3: Use CREATE_NEW_PROCESS_GROUP to prevent Windows from killing child
        detector_process = subprocess.Popen(
            [os.sys.executable, '-u', 'detector.py'],  # -u = unbuffered
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            cwd=os.path.dirname(os.path.abspath(__file__)),
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP  # PROBLEM 3: Windows process group isolation
        )
        
        print(f"[DETECTOR] Subprocess started, PID: {detector_process.pid}")
        
        # Wait for [READY] signal from detector
        start_time = time.time()
        timeout = 30  # 30 second timeout for model load
        
        while time.time() - start_time < timeout:
            # Check if process died
            if detector_process.poll() is not None:
                try:
                    stderr_out = detector_process.stderr.read()
                    print(f"[FATAL] Detector process died during init")
                    if stderr_out:
                        print(f"[STDERR] {stderr_out[:500]}")
                except:
                    pass
                detector_process = None
                detector_ready = False
                return False
            
            # Try to read [READY]
            try:
                line = detector_process.stdout.readline()
                if line and '[READY]' in line:
                    detector_ready = True
                    print("[SUCCESS] Detector process loaded and ready!")
                    
                    # FIX 3: Start stderr reader thread to prevent buffer overflow
                    stderr_thread = threading.Thread(
                        target=read_detector_stderr,
                        args=(detector_process,),
                        daemon=True
                    )
                    stderr_thread.start()
                    
                    return True
            except:
                pass
            
            time.sleep(0.1)
        
        # Timeout - check if still alive
        if detector_process.poll() is None:
            print("[INFO] Detector model loading, process alive...")
            detector_ready = True
            return True
        else:
            print("[FATAL] Detector died during initialization")
            detector_process = None
            detector_ready = False
            return False
    
    except Exception as e:
        print(f"[FATAL] Could not start detector: {e}")
        import traceback
        traceback.print_exc()
        detector_process = None
        detector_ready = False
        return False

def read_detector_stderr(proc):
    """FIX 3: Read stderr in background thread to prevent buffer overflow on Windows
    
    If you don't read stderr, Windows will terminate the process.
    This daemon thread prevents that.
    """
    try:
        for line in proc.stderr:
            print(f"[DETECTOR STDERR] {line.strip()}")
    except:
        pass

# Load COCO classes for API
COCO_CLASSES = [
    'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck', 'boat',
    'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench', 'cat', 'dog',
    'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe', 'backpack', 'umbrella',
    'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball', 'kite',
    'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket', 'bottle',
    'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple', 'sandwich',
    'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake', 'chair', 'couch',
    'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop', 'mouse', 'remote',
    'keyboard', 'microwave', 'oven', 'toaster', 'sink', 'refrigerator', 'book', 'clock',
    'vase', 'scissors', 'teddy bear', 'hair drier', 'toothbrush'
]

# Statistics
stats = {
    'total_frames': 0,
    'total_detections': 0,
    'detections_by_class': {},
    'detector_crashes': 0,
}

def detect_in_subprocess(frame_b64):
    """Send frame to detector subprocess and get results
    
    Detector is persistent - model stays in memory, responds to each request
    CRITICAL: All stdin/stdout access must be protected by detector_lock to prevent
    race conditions when Flask handles multiple requests concurrently.
    """
    global detector_process, detector_ready, stats
    import time
    
    # Check detector health - if dead, something is very wrong
    if detector_process is None or detector_process.poll() is not None:
        print(f"[ERROR] Detector process is not alive!")
        detector_ready = False
        stats['detector_crashes'] += 1
        return {'detections': [], 'error': 'detector_dead'}
    
    # PROBLEM 2 FIX: Use detector_lock to prevent race conditions
    # Without this, concurrent requests can corrupt the JSON stream and kill the worker
    with detector_lock:
        try:
            # Send frame request to detector
            request_data = json.dumps({'frame': frame_b64})
            detector_process.stdin.write(request_data + '\n')
            detector_process.stdin.flush()
            
            # Read response from detector
            start_time = time.time()
            response_timeout = 3  # 3 second timeout
            
            while time.time() - start_time < response_timeout:
                try:
                    response_line = detector_process.stdout.readline()
                    
                    if response_line:
                        result = json.loads(response_line)
                        # Log detections
                        if result.get('detections'):
                            print(f"[REAL] YOLOv8 detected: {[d['class'] for d in result['detections']]}")
                        return result
                except json.JSONDecodeError:
                    # Bad JSON from detector
                    print(f"[ERROR] Invalid JSON from detector")
                    continue
                except Exception as read_error:
                    # Read error
                    pass
                
                time.sleep(0.05)
            
            # Timeout waiting for response
            print(f"[TIMEOUT] No response from detector after {response_timeout}s")
            return {'detections': [], 'error': 'timeout'}
        
        except Exception as e:
            print(f"[ERROR] Subprocess communication error: {e}")
            detector_ready = False
            stats['detector_crashes'] += 1
            return {'detections': [], 'error': str(e)}

# Routes
@app.route('/')
def index():
    """Serve frontend"""
    return render_template('index.html')

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'mode': 'production',
        'detector_active': detector_process is not None,
        'timestamp': datetime.now().isoformat(),
        'frames_processed': stats['total_frames'],
        'total_detections': stats['total_detections'],
        'detector_restarts': stats['detector_crashes']
    })

@app.route('/api/classes')
def get_classes():
    """Get available COCO classes"""
    return jsonify({
        'total_classes': len(COCO_CLASSES),
        'classes': COCO_CLASSES
    })

@app.route('/api/detect', methods=['POST'])
def detect():
    """Detect objects in frame using subprocess"""
    try:
        data = request.get_json()
        
        # Handle both 'frame' and 'image' field names
        frame_data = data.get('frame') or data.get('image') or ''
        
        if not frame_data:
            return jsonify({
                'success': False,
                'error': 'No frame data',
                'detections': []
            }), 400
        
        # If it's a data URL, extract the base64 part
        if isinstance(frame_data, str) and frame_data.startswith('data:'):
            # Format: data:image/jpeg;base64,XXXXX
            frame_b64 = frame_data.split(',')[1] if ',' in frame_data else frame_data
        else:
            frame_b64 = frame_data
        
        # Update stats
        stats['total_frames'] += 1
        
        # Send to detector subprocess
        result = detect_in_subprocess(frame_b64)
        
        if 'error' in result:
            return jsonify({
                'success': False,
                'error': result['error'],
                'detections': []
            })
        
        # Update detection stats
        if 'detections' in result:
            detections = result['detections']
            stats['total_detections'] += len(detections)
            
            for det in detections:
                class_name = det['class']
                stats['detections_by_class'][class_name] = stats['detections_by_class'].get(class_name, 0) + 1
        
        # Return response
        return jsonify({
            'success': True,
            'detections': result.get('detections', []),
            'frame_number': stats['total_frames'],
            'annotated_image': frame_data  # Echo back original frame
        })
    
    except Exception as e:
        print(f"[ERROR] Detection route failed: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'detections': []
        }), 500

@app.route('/api/statistics')
def get_statistics():
    """Get session statistics"""
    return jsonify({
        'total_frames_processed': stats['total_frames'],
        'total_detections': stats['total_detections'],
        'detections_by_class': stats['detections_by_class'],
        'detector_crashes': stats['detector_crashes'],
        'mode': 'production',
        'session_timestamp': datetime.now().isoformat()
    })

@app.teardown_appcontext
def cleanup(error):
    """Clean up detector process on shutdown"""
    global detector_process
    if detector_process is not None:
        try:
            detector_process.terminate()
            detector_process.wait(timeout=2)
        except:
            detector_process.kill()
        detector_process = None

if __name__ == '__main__':
    print("\n" + "="*70)
    print("AI-POWERED ASSISTIVE SYSTEM FOR VISUALLY IMPAIRED")
    print("="*70)
    print("\n[ARCHITECTURE] Process Isolation:")
    print("  - Main Process: Flask Web Server")
    print("  - Worker Process: YOLOv8 Object Detector (Isolated)")
    print("  - Communication: JSON over subprocess pipes")
    print("\n[BENEFIT] If detector crashes -> web app stays alive")
    print("\n[INFO] Starting Flask server...")
    print("[INFO] Frontend:  http://localhost:5000/")
    print("[INFO] API:       http://localhost:5000/api/")
    print("\n[STATUS] Press Ctrl+C to stop the server")
    print("="*70 + "\n")
    
    # Start persistent detector subprocess once at startup
    print("[INIT] Starting persistent detector worker process...")
    if init_detector_at_startup():
        print("[INIT] Detector worker ready")
    else:
        print("[WARNING] Could not start detector - will run in demo mode")
    
    # Run server
    # FIX 5: Disable threaded mode - Torch + threaded Flask = unstable
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=False  # FIX 5: Disable threaded mode for Torch stability
    )
