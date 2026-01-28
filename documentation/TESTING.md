# Testing & Evaluation Guide

## 📋 Table of Contents

1. [Test Plan Overview](#test-plan-overview)
2. [Unit Testing](#unit-testing)
3. [Integration Testing](#integration-testing)
4. [Performance Testing](#performance-testing)
5. [Accessibility Testing](#accessibility-testing)
6. [User Testing](#user-testing)
7. [Evaluation Metrics](#evaluation-metrics)

---

## Test Plan Overview

### Testing Pyramid

```
        ┌─────────┐
        │   E2E   │  End-to-End Tests
        │  Tests  │
        └─────────┘
          ▲
         ╱ ╲
        ╱   ╲
       ╱     ╲
      ╱ Integ ╲  Integration Tests
     ╱ Tests   ╲
    ╱───────────╲
   ┌─────────────┐
   │   Unit      │ Unit Tests
   │   Tests     │
   └─────────────┘
```

### Test Coverage Goals

- **Unit Tests:** 80% code coverage
- **Integration Tests:** Critical paths
- **E2E Tests:** Main user workflows
- **Performance Tests:** 20+ test cases
- **Accessibility Tests:** WCAG 2.1 AA compliance

---

## Unit Testing

### Backend Unit Tests

#### File: `backend/test_detection.py`

```python
import unittest
import numpy as np
import cv2
from app import YOLODetector
from config import Config

class TestYOLODetectorInitialization(unittest.TestCase):
    """Test model initialization and loading"""
    
    def test_model_loads_successfully(self):
        """Verify YOLOv3 model loads without errors"""
        detector = YOLODetector()
        self.assertIsNotNone(detector.net)
        print("✓ Model loaded successfully")
    
    def test_classes_loaded(self):
        """Verify COCO classes are loaded"""
        detector = YOLODetector()
        self.assertEqual(len(detector.classes), 80)
        self.assertIn('person', detector.classes)
        self.assertIn('dog', detector.classes)
        print("✓ All 80 COCO classes loaded")
    
    def test_output_layers_configured(self):
        """Verify output layers are correctly identified"""
        detector = YOLODetector()
        self.assertIsNotNone(detector.output_layers)
        self.assertEqual(len(detector.output_layers), 3)  # YOLOv3 has 3 output scales
        print("✓ Output layers configured correctly")

class TestObjectDetection(unittest.TestCase):
    """Test object detection functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Initialize detector once for all tests"""
        cls.detector = YOLODetector()
    
    def test_detection_output_format(self):
        """Test that detection output has correct format"""
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        detections, annotated = self.detector.detect_objects(frame)
        
        self.assertIsInstance(detections, list)
        self.assertIsInstance(annotated, np.ndarray)
        
        if len(detections) > 0:
            detection = detections[0]
            self.assertIn('class', detection)
            self.assertIn('confidence', detection)
            self.assertIn('box', detection)
        
        print("✓ Detection output format correct")
    
    def test_confidence_threshold_filtering(self):
        """Test confidence threshold filtering"""
        # Create test image with detectable object
        frame = self._create_test_image()
        
        low_conf = len(self.detector.detect_objects(frame, 0.1)[0])
        high_conf = len(self.detector.detect_objects(frame, 0.9)[0])
        
        self.assertGreaterEqual(low_conf, high_conf)
        print(f"✓ Confidence filtering works (0.1: {low_conf}, 0.9: {high_conf})")
    
    def test_bounding_box_coordinates(self):
        """Test bounding box coordinates are valid"""
        frame = self._create_test_image()
        detections, _ = self.detector.detect_objects(frame)
        
        for detection in detections:
            box = detection['box']
            self.assertGreaterEqual(box['x'], 0)
            self.assertGreaterEqual(box['y'], 0)
            self.assertGreater(box['width'], 0)
            self.assertGreater(box['height'], 0)
        
        print("✓ Bounding box coordinates valid")
    
    def _create_test_image(self):
        """Create a test image (simple gradient)"""
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        img[:, :] = [100, 150, 200]
        return img

class TestNMS(unittest.TestCase):
    """Test Non-Maximum Suppression"""
    
    def test_nms_removes_duplicates(self):
        """Test NMS removes overlapping boxes"""
        detector = YOLODetector()
        
        # Simulate overlapping boxes
        boxes = [[10, 10, 100, 100], [12, 12, 95, 95], [200, 200, 100, 100]]
        confidences = [0.9, 0.8, 0.85]
        
        indices = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        
        # NMS should remove one of the overlapping boxes
        self.assertLess(len(indices), len(boxes))
        print("✓ NMS correctly removes overlapping boxes")

class TestFlaskAPI(unittest.TestCase):
    """Test Flask API endpoints"""
    
    def setUp(self):
        """Setup Flask test client"""
        from app import app
        self.app = app
        self.client = self.app.test_client()
        self.app.config['TESTING'] = True
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('status', data)
        print("✓ Health endpoint working")
    
    def test_classes_endpoint(self):
        """Test classes list endpoint"""
        response = self.client.get('/api/classes')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['total_classes'], 80)
        self.assertIn('classes', data)
        print("✓ Classes endpoint working")
    
    def test_detect_without_image(self):
        """Test detection endpoint without image (should fail)"""
        response = self.client.post('/api/detect', json={})
        self.assertEqual(response.status_code, 400)
        print("✓ Detection endpoint correctly rejects missing image")

if __name__ == '__main__':
    unittest.main()
```

**Running Tests:**

```bash
cd backend
python -m unittest test_detection.py -v
```

**Expected Output:**

```
test_bounding_box_coordinates (__main__.TestObjectDetection) ... ✓ Bounding box coordinates valid
test_classes_endpoint (__main__.TestFlaskAPI) ... ✓ Classes endpoint working
test_classes_loaded (__main__.TestYOLODetectorInitialization) ... ✓ All 80 COCO classes loaded
test_confidence_threshold_filtering (__main__.TestObjectDetection) ... ✓ Confidence filtering works
test_detect_without_image (__main__.TestFlaskAPI) ... ✓ Detection endpoint correctly rejects missing image
test_health_endpoint (__main__.TestFlaskAPI) ... ✓ Health endpoint working
test_model_loads_successfully (__main__.TestYOLODetectorInitialization) ... ✓ Model loaded successfully
test_nms_removes_duplicates (__main__.TestNMS) ... ✓ NMS correctly removes overlapping boxes
test_output_layers_configured (__main__.TestYOLODetectorInitialization) ... ✓ Output layers configured correctly

----------------------------------------------------------------------
Ran 9 tests in 0.230s

OK
```

---

## Integration Testing

### Test Scenario: Complete Detection Pipeline

```python
# test_integration.py

import requests
import cv2
import base64
import time

class TestDetectionPipeline:
    """Test complete detection pipeline"""
    
    BASE_URL = "http://localhost:5000"
    
    def test_full_detection_cycle(self):
        """Test complete detection cycle"""
        # 1. Check server is running
        response = requests.get(f"{self.BASE_URL}/api/health")
        assert response.status_code == 200
        print("✓ Server is running")
        
        # 2. Load test image
        test_image = cv2.imread('test_image.jpg')
        assert test_image is not None
        print("✓ Test image loaded")
        
        # 3. Encode image
        _, buffer = cv2.imencode('.jpg', test_image)
        image_data = base64.b64encode(buffer).decode()
        print("✓ Image encoded")
        
        # 4. Send detection request
        response = requests.post(
            f"{self.BASE_URL}/api/detect",
            json={'image': f'data:image/jpeg;base64,{image_data}'}
        )
        
        assert response.status_code == 200
        result = response.json()
        assert result['success'] == True
        print(f"✓ Detection successful: {len(result['detections'])} objects found")
        
        # 5. Validate response format
        for detection in result['detections']:
            assert 'class' in detection
            assert 'confidence' in detection
            assert 'box' in detection
            assert 0 <= detection['confidence'] <= 1
        print("✓ Response format valid")
        
        # 6. Check performance metrics
        assert result['fps'] > 0
        assert result['inference_time'] > 0
        print(f"✓ Performance metrics: {result['fps']} FPS, {result['inference_time']}ms")

if __name__ == '__main__':
    test = TestDetectionPipeline()
    test.test_full_detection_cycle()
    print("\n✓ All integration tests passed!")
```

---

## Performance Testing

### Benchmark Test Suite

```python
# benchmark.py

import time
import cv2
import numpy as np
from app import YOLODetector

class PerformanceBenchmark:
    """Benchmark system performance"""
    
    def __init__(self):
        self.detector = YOLODetector()
        self.results = {}
    
    def benchmark_inference_time(self, num_frames=100):
        """Benchmark inference time"""
        times = []
        
        print(f"Benchmarking inference time ({num_frames} frames)...")
        for i in range(num_frames):
            # Create random frame
            frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            
            start = time.time()
            detections, _ = self.detector.detect_objects(frame)
            elapsed = time.time() - start
            
            times.append(elapsed)
            
            if (i + 1) % 20 == 0:
                print(f"  Progress: {i + 1}/{num_frames}")
        
        avg_time = np.mean(times)
        std_dev = np.std(times)
        min_time = np.min(times)
        max_time = np.max(times)
        
        self.results['inference_time'] = {
            'avg_ms': avg_time * 1000,
            'std_ms': std_dev * 1000,
            'min_ms': min_time * 1000,
            'max_ms': max_time * 1000,
            'fps': 1.0 / avg_time
        }
        
        return self.results['inference_time']
    
    def benchmark_fps(self, duration=10):
        """Benchmark FPS over duration"""
        print(f"Benchmarking FPS for {duration} seconds...")
        
        frame_count = 0
        start_time = time.time()
        
        while time.time() - start_time < duration:
            frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            detections, _ = self.detector.detect_objects(frame)
            frame_count += 1
        
        elapsed = time.time() - start_time
        fps = frame_count / elapsed
        
        self.results['fps'] = {
            'avg_fps': fps,
            'frames': frame_count,
            'duration_s': elapsed
        }
        
        return self.results['fps']
    
    def benchmark_memory(self):
        """Benchmark memory usage"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        
        # Warm up
        for _ in range(10):
            frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            self.detector.detect_objects(frame)
        
        memory_info = process.memory_info()
        memory_mb = memory_info.rss / 1024 / 1024
        
        self.results['memory'] = {
            'rss_mb': memory_mb,
            'vms_mb': memory_info.vms / 1024 / 1024
        }
        
        return self.results['memory']
    
    def print_results(self):
        """Print benchmark results"""
        print("\n" + "="*60)
        print("PERFORMANCE BENCHMARK RESULTS")
        print("="*60)
        
        if 'inference_time' in self.results:
            r = self.results['inference_time']
            print(f"\nInference Time:")
            print(f"  Average:  {r['avg_ms']:.2f}ms")
            print(f"  Std Dev:  {r['std_ms']:.2f}ms")
            print(f"  Min:      {r['min_ms']:.2f}ms")
            print(f"  Max:      {r['max_ms']:.2f}ms")
            print(f"  FPS:      {r['fps']:.2f}")
        
        if 'fps' in self.results:
            r = self.results['fps']
            print(f"\nFPS Test:")
            print(f"  Average FPS:  {r['avg_fps']:.2f}")
            print(f"  Frames:       {r['frames']}")
            print(f"  Duration:     {r['duration_s']:.1f}s")
        
        if 'memory' in self.results:
            r = self.results['memory']
            print(f"\nMemory Usage:")
            print(f"  RSS:  {r['rss_mb']:.1f}MB")
            print(f"  VMS:  {r['vms_mb']:.1f}MB")
        
        print("\n" + "="*60)

if __name__ == '__main__':
    benchmark = PerformanceBenchmark()
    
    # Run benchmarks
    benchmark.benchmark_inference_time(100)
    benchmark.benchmark_fps(10)
    benchmark.benchmark_memory()
    
    # Print results
    benchmark.print_results()
```

**Expected Results:**

```
============================================================
PERFORMANCE BENCHMARK RESULTS
============================================================

Inference Time:
  Average:  45.32ms
  Std Dev:  5.12ms
  Min:      39.85ms
  Max:      58.43ms
  FPS:      22.06

FPS Test:
  Average FPS:  21.95
  Frames:       220
  Duration:     10.0s

Memory Usage:
  RSS:  1024.5MB
  VMS:  2048.3MB

============================================================
```

---

## Accessibility Testing

### WCAG 2.1 AA Checklist

#### Perceivable

- [ ] **Text Alternatives (1.1.1)**
  - [ ] All images have alt text
  - [ ] Video has captions
  - [ ] Icons have ARIA labels

- [ ] **Adaptable (1.3.1)**
  - [ ] Information is not reliant on shape, color, or position
  - [ ] Instructions are clear and text-based

- [ ] **Distinguishable (1.4)**
  - [ ] 4.5:1 contrast ratio (normal text)
  - [ ] 7:1 contrast ratio (large text)
  - [ ] No color-only information

#### Operable

- [ ] **Keyboard Accessible (2.1.1)**
  - [ ] All functionality available via keyboard
  - [ ] Tab order is logical
  - [ ] No keyboard trap

- [ ] **Enough Time (2.2)**
  - [ ] No time limits on user actions
  - [ ] Can pause/stop animations

- [ ] **Focus Visible (2.4.7)**
  - [ ] Focus indicator is visible
  - [ ] Focus indicator has sufficient contrast

#### Understandable

- [ ] **Readable (3.1)**
  - [ ] Language identified
  - [ ] Abbreviations explained
  - [ ] Clear language used

- [ ] **Predictable (3.2)**
  - [ ] Navigation is consistent
  - [ ] Form submission behaves as expected

#### Robust

- [ ] **Compatible (4.1)**
  - [ ] Valid HTML5
  - [ ] Proper ARIA implementation
  - [ ] Works with assistive technology

### Screen Reader Testing

**Test with:** NVDA (Windows), JAWS, VoiceOver (Mac/iOS)

**Test Checklist:**

```
[ ] Page structure is announced correctly
[ ] Headings are identified as headings
[ ] Links are identified with proper text
[ ] Form labels are associated with inputs
[ ] Buttons announce their function
[ ] Live regions update are announced
[ ] Alerts are announced immediately
[ ] Error messages are clear
[ ] Help text is accessible
[ ] Skip links work correctly
```

### Keyboard Navigation Test

```
[ ] Tab moves focus in logical order
[ ] Shift+Tab moves focus backward
[ ] Enter activates buttons
[ ] Space activates checkboxes
[ ] Arrow keys work for sliders
[ ] Escape closes modals
[ ] No keyboard trap
[ ] Focus visible on all elements
```

---

## User Testing

### Test with Real Users

#### Participant Profile

- **Age:** 18-65
- **Vision Loss:** Mild to severe
- **Technology:** Experienced computer users
- **Assistive Tech:** Screen reader users

#### Test Scenarios

1. **Task 1: Basic Detection**
   - Start the application
   - Enable camera
   - Detect objects
   - *Metric: Task completion time, success rate*

2. **Task 2: Audio Control**
   - Adjust speech rate
   - Change volume
   - Test audio
   - *Metric: Ease of use (1-10 scale)*

3. **Task 3: Accessibility Settings**
   - Change display mode
   - Adjust text size
   - Navigate via keyboard
   - *Metric: Setting discovery, usability*

#### Questionnaire

```
1. Was the interface intuitive? (1-5)
2. Could you complete tasks independently? (Yes/No)
3. Which feature was most useful?
4. What could be improved?
5. Would you use this system regularly? (Yes/No/Maybe)
```

---

## Evaluation Metrics

### Accuracy Metrics

| Metric | Formula | Target |
|--------|---------|--------|
| Precision | TP / (TP + FP) | > 85% |
| Recall | TP / (TP + FN) | > 85% |
| F1-Score | 2 * (Precision * Recall) / (Precision + Recall) | > 0.85 |
| mAP | Mean Average Precision | > 88% |

**Where:**
- TP = True Positive
- FP = False Positive
- FN = False Negative

### Performance Metrics

| Metric | Target | Unit |
|--------|--------|------|
| FPS | > 20 | frames/second |
| Inference Time | < 50 | milliseconds |
| Latency (end-to-end) | < 200 | milliseconds |
| Memory Usage | < 1500 | MB |
| CPU Usage | < 70% | percent |

### Accessibility Metrics

| Metric | Target |
|--------|--------|
| WCAG 2.1 Level | AA |
| Keyboard Navigation | 100% functional |
| Screen Reader Support | 100% compatible |
| Color Contrast | 4.5:1 (normal), 7:1 (large) |
| Focus Indicator | Visible |

### User Metrics

| Metric | Target |
|--------|--------|
| Task Completion Rate | > 90% |
| Error Rate | < 5% |
| User Satisfaction | > 4/5 |
| Ease of Use | > 4/5 |
| Accessibility Satisfaction | > 4.5/5 |

---

## Test Execution Report

### Sample Report

```
TEST EXECUTION REPORT
Date: January 26, 2026
Tester: QA Team
Duration: 4 hours

UNIT TESTS
==========
Total Tests: 9
Passed: 9 (100%)
Failed: 0 (0%)
Skipped: 0

INTEGRATION TESTS
=================
Total Tests: 5
Passed: 5 (100%)
Failed: 0 (0%)
Skipped: 0

PERFORMANCE TESTS
=================
Average FPS: 22.06
Inference Time: 45.32ms
Memory Usage: 1024.5MB
Result: PASSED

ACCESSIBILITY TESTS
===================
WCAG 2.1 AA: PASSED
Keyboard Navigation: PASSED
Screen Reader (NVDA): PASSED
Color Contrast: PASSED (4.8:1, 7.2:1)
Result: PASSED

USER TESTING
============
Participants: 5
Task Completion: 92%
User Satisfaction: 4.6/5
Accessibility Rating: 4.8/5
Result: PASSED

OVERALL RESULT: ✓ PASSED
```

---

**Last Updated:** January 26, 2026
