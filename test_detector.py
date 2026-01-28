#!/usr/bin/env python3
"""Simple test script for YOLOv8 detector worker"""

import cv2
import base64
import json
import urllib.request
import numpy as np
import time

def create_test_frame():
    """Create a test frame with some content"""
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    # Draw a white rectangle in the middle
    cv2.rectangle(frame, (100, 100), (540, 380), (255, 255, 255), -1)
    cv2.putText(frame, 'TEST FRAME', (250, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    return frame

def test_detection():
    """Send test frame to detector API"""
    print("[TEST] Creating test frame...")
    frame = create_test_frame()
    
    print("[TEST] Encoding frame to base64...")
    _, buffer = cv2.imencode('.jpg', frame)
    b64_frame = base64.b64encode(buffer).decode('utf-8')
    
    print("[TEST] Sending detection request to http://localhost:5000/api/detect")
    data = json.dumps({'frame': b64_frame}).encode('utf-8')
    request = urllib.request.Request('http://localhost:5000/api/detect', 
                                     data=data, 
                                     headers={'Content-Type': 'application/json'})
    
    try:
        print("[TEST] Waiting for response...")
        response = urllib.request.urlopen(request, timeout=10)
        result = json.loads(response.read().decode())
        print(f"[SUCCESS] Detection response: {result}")
        
        if result.get('detections'):
            print(f"[DETECTED] Objects: {[d['class'] for d in result['detections']]}")
        else:
            print("[INFO] No objects detected (expected with test frame)")
        
        return True
    except urllib.error.URLError as e:
        print(f"[ERROR] Connection failed: {e}")
        print("[INFO] Make sure Flask server is running on localhost:5000")
        return False
    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON response: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        return False

if __name__ == '__main__':
    print("\n" + "="*70)
    print("YOLOv8 DETECTOR WORKER TEST")
    print("="*70 + "\n")
    
    # Try multiple times with backoff
    max_attempts = 5
    for attempt in range(1, max_attempts + 1):
        print(f"\n[ATTEMPT {attempt}/{max_attempts}] Testing detector...")
        if test_detection():
            print("\n[SUCCESS] Detector is working correctly!")
            break
        
        if attempt < max_attempts:
            wait_time = 2 ** attempt  # Exponential backoff
            print(f"[INFO] Waiting {wait_time} seconds before retry...")
            time.sleep(wait_time)
    else:
        print("\n[FAILED] Could not connect to detector after multiple attempts")

    print("\n" + "="*70 + "\n")
