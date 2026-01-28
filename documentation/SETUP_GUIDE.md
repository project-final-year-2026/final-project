# Complete Setup & Deployment Guide

## 🚀 Get Started in 15 Minutes

This guide walks you through setting up the entire project from scratch on Windows.

---

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] **Python 3.8+** - Download from [python.org](https://www.python.org/)
- [ ] **Modern Browser** - Chrome, Firefox, Edge, or Safari
- [ ] **Webcam** - Built-in or USB
- [ ] **Internet Connection** - For downloading dependencies
- [ ] **Administrator Access** - For installing software (if needed)

**Check Python Installation:**

```bash
python --version
# Output: Python 3.8.0 or higher
```

---

## Step-by-Step Setup (Windows)

### Step 1: Navigate to Project Directory

```bash
cd C:\Users\bharg\OneDrive\Desktop\final project
dir
```

**Expected output:**
```
Directory listing of final project:

  backend/
  frontend/
  models/
  documentation/
  README.md
  .env.example
```

### Step 2: Create Virtual Environment

A virtual environment isolates project dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Verify activation (should see 'venv' prefix in terminal)
```

**Expected output:**
```
(venv) C:\Users\bharg\OneDrive\Desktop\final project>
```

### Step 3: Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt --upgrade
```

**Expected output (may take 2-5 minutes):**
```
Collecting Flask==2.3.2
  Downloading Flask-2.3.2-py3-none-any.whl (96 kB)
  ...
  
Successfully installed Flask-2.3.2 opencv-python-4.8.0.76 numpy-1.24.3 ...
```

**If installation fails:**

```bash
# Try upgrading pip first
python -m pip install --upgrade pip

# Then try again
pip install -r requirements.txt
```

### Step 4: Download YOLOv3 Model Files

The model files are too large to include in the repository. Download them:

#### Option A: Automated (Recommended)

Create `backend/download_models.py`:

```python
#!/usr/bin/env python3
"""Download YOLOv3 model files"""

import os
import urllib.request
import ssl

# Bypass SSL verification (if needed)
ssl._create_default_https_context = ssl._create_unverified_context

URLS = {
    'yolov3.weights': 'https://pjreddie.com/media/files/yolov3.weights',
    'yolov3.cfg': 'https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg',
    'coco.names': 'https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names'
}

MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', 'models')
os.makedirs(MODEL_DIR, exist_ok=True)

def download_file(url, filepath):
    """Download file with progress indicator"""
    if os.path.exists(filepath):
        print(f"✓ {os.path.basename(filepath)} already exists")
        return True
    
    try:
        print(f"Downloading {os.path.basename(filepath)} ({os.path.getsize(filepath) / 1024 / 1024:.1f}MB)...")
        urllib.request.urlretrieve(url, filepath)
        print(f"✓ Downloaded successfully")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("Downloading YOLOv3 Model Files")
    print("=" * 50)
    
    success = True
    for filename, url in URLS.items():
        filepath = os.path.join(MODEL_DIR, filename)
        if not download_file(url, filepath):
            success = False
    
    if success:
        print("\n✓ All model files ready!")
        print(f"Location: {MODEL_DIR}")
    else:
        print("\n✗ Some files failed. Try again or download manually.")

if __name__ == '__main__':
    main()
```

Then run it:

```bash
python download_models.py
```

#### Option B: Manual Download

1. Download `yolov3.weights` (237 MB) from:
   https://pjreddie.com/media/files/yolov3.weights

2. Place in `models/` folder

3. The `yolov3.cfg` and `coco.names` files are small and included.

### Step 5: Verify Installation

```bash
cd backend
python -c "from app import YOLODetector; d = YOLODetector()"
```

**Expected output:**
```
✓ YOLOv3 model loaded successfully
```

**If you see an error:**

```
✗ Error loading YOLOv3 model: No such file or directory: '.../models/yolov3.weights'
```

This means model files weren't downloaded. Go back to Step 4.

### Step 6: Start the Backend Server

```bash
python app.py
```

**Expected output:**
```
============================================================
AI-Powered Assistive System - Backend Server
============================================================
Server starting at http://localhost:5000
Press CTRL+C to stop the server
============================================================

 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### Step 7: Open the Application

In a **new terminal** (keep backend running), open your browser:

```
http://localhost:5000
```

**Expected:**
- Web interface loads
- Status shows "Camera: Initializing..."
- No console errors

### Step 8: Test Camera Access

1. Click "Start Camera"
2. **Browser will ask for camera permission** - Click "Allow"
3. Live video should appear
4. Status changes to "Camera active - Detection running"
5. Click "Start Camera" again to stop

### Step 9: Test Object Detection

With camera running:
- Point camera at objects
- System should announce detected objects
- Confidence scores appear on screen
- FPS metrics update in real-time

### Step 10: Test Accessibility Features

1. Open Settings section
2. Try "High Contrast" mode
3. Try "Extra Large" text
4. Test keyboard navigation with Tab key
5. Click "Test Audio" button

**✅ If all steps worked, congratulations! The system is ready.**

---

## Troubleshooting Setup Issues

### Python Not Found

**Error:**
```
'python' is not recognized as an internal or external command
```

**Solution:**
- Add Python to PATH
- Use `python3` instead of `python`
- Reinstall Python, checking "Add to PATH"

### Virtual Environment Not Activating

**Error:**
```
venv\Scripts\activate : File cannot be loaded
```

**Solution (PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then try activating again.

### Pip Installation Fails

**Error:**
```
ERROR: Could not find a version that satisfies the requirement
```

**Solutions:**
1. Update pip: `python -m pip install --upgrade pip`
2. Clear cache: `pip install --no-cache-dir -r requirements.txt`
3. Install individually: `pip install Flask==2.3.2` (one by one)

### OpenCV Import Error

**Error:**
```
ImportError: libGL.so.1: cannot open shared object file
```

**Solution:**
```bash
pip install --upgrade opencv-python
# Or use contrib version:
pip install opencv-contrib-python==4.8.0.76
```

### Model Files Not Downloading

**Error:**
```
✗ Error: [SSL: CERTIFICATE_VERIFY_FAILED]
```

**Solution:**
- Manual download from: https://pjreddie.com/darknet/yolo/
- Or disable SSL (in download script, already done above)

### Port 5000 Already in Use

**Error:**
```
Address already in use
```

**Solution:**
```bash
# Find process using port
netstat -ano | findstr :5000

# Kill the process
taskkill /PID <PID> /F

# Or use different port in app.py
app.run(port=5001)
```

### Camera Permission Denied

**Error:**
- Browser shows "Permission denied" for camera

**Solution:**
- Check browser camera permissions
- Reset site data: Settings → Privacy → Cookies and site data
- Try different browser
- Check Windows Privacy settings

### Slow Performance / Low FPS

**Solutions:**
1. Close other applications
2. Update GPU drivers
3. Lower video resolution in frontend
4. Reduce YOLO input size (trade accuracy for speed)

---

## Production Deployment

### Using Gunicorn (Better for Production)

```bash
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# With access logs
gunicorn -w 4 -b 0.0.0.0:5000 --access-logfile - app:app
```

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY models/ ./models/

WORKDIR /app/backend

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:

```bash
# Build
docker build -t yolo-assistive-system .

# Run
docker run -p 5000:5000 yolo-assistive-system
```

### Cloud Deployment (AWS Example)

1. Create EC2 instance (t3.medium or larger)
2. Install Python, dependencies
3. Clone project
4. Run Gunicorn with systemd service
5. Use Nginx as reverse proxy
6. Enable HTTPS with Let's Encrypt
7. Set up auto-scaling if needed

---

## Configuration

### Environment Variables

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env`:

```
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
CAMERA_WIDTH=640
CAMERA_HEIGHT=480
CONFIDENCE_THRESHOLD=0.5
```

### Backend Configuration

In `backend/config.py`, adjust:

```python
# Model paths
WEIGHTS_PATH = '...yolov3.weights'
CONFIG_PATH = '...yolov3.cfg'
COCO_NAMES_PATH = '...coco.names'

# Detection parameters
CONFIDENCE_THRESHOLD = 0.5
NMS_THRESHOLD = 0.4

# Performance
INPUT_SIZE = 416
SCALE_FACTOR = 0.00392
```

---

## Performance Optimization

### For Slower Machines

```python
# Reduce inference precision
net = cv2.dnn.readNet(weights_path, config_path)
net.setPreferableBackend(cv2.dnn.DNN_BACKEND_DEFAULT)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)  # Force CPU

# Reduce input size for speed
INPUT_SIZE = 320  # Instead of 416
```

### For High Performance

```python
# Enable GPU (if CUDA available)
net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)

# Increase batch processing
BATCH_SIZE = 4
```

---

## Database Setup (Optional, for Future Features)

If you want to add user preferences storage:

```bash
pip install SQLAlchemy psycopg2-binary  # PostgreSQL

# Or
pip install flask-sqlalchemy
```

Create `backend/models.py`:

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    settings = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

---

## Development Workflow

### During Development

```bash
# Terminal 1: Backend
cd backend
python app.py

# Terminal 2: Frontend (optional, for faster refreshes)
cd frontend
python -m http.server 8000
```

### Making Changes

**Backend:** Changes auto-reload (due to debug=True)
**Frontend:** Refresh browser after changes

### Version Control (Git)

```bash
git init
git add .
git commit -m "Initial commit: AI-Powered Assistive System"

# Add to GitHub/GitLab
git remote add origin <repository-url>
git push -u origin main
```

### Project Structure for Version Control

Create `.gitignore`:

```
venv/
__pycache__/
*.pyc
.env
.DS_Store
models/*.weights
*.log
node_modules/
```

---

## Monitoring & Logging

### Access Server Logs

```bash
# Flask development server (already shown in console)
# See all requests and errors

# With Gunicorn
gunicorn --access-logfile access.log --error-logfile error.log -w 4 app:app
```

### Health Checks

```bash
curl http://localhost:5000/api/health

# Response:
{
  "status": "healthy",
  "model_loaded": true,
  "total_frames_processed": 150
}
```

---

## Security Considerations

### For Production

1. **HTTPS Only:**
   ```bash
   # Use SSL certificate
   gunicorn --certfile=cert.pem --keyfile=key.pem app:app
   ```

2. **CORS Restrictions:**
   ```python
   CORS(app, resources={r"/api/*": {"origins": ["yourdomain.com"]}})
   ```

3. **Rate Limiting:**
   ```bash
   pip install flask-limiter
   ```

4. **Input Validation:**
   - Validate image size
   - Check JPEG format
   - Limit request size

5. **Remove Debug Mode:**
   ```python
   app.run(debug=False)
   ```

---

## Performance Metrics to Monitor

### Track These Metrics

```
- FPS (frames per second)
- Inference time (milliseconds)
- Server response time (milliseconds)
- Error rate (per 1000 requests)
- Memory usage (MB)
- CPU usage (%)
- Camera uptime (%)
```

### Add Monitoring

```python
import time
from datetime import datetime

class MetricsCollector:
    def __init__(self):
        self.metrics = {
            'start_time': datetime.now(),
            'requests': 0,
            'errors': 0,
            'total_inference_time': 0
        }
    
    def record_request(self, inference_time):
        self.metrics['requests'] += 1
        self.metrics['total_inference_time'] += inference_time
    
    def get_avg_inference_time(self):
        if self.metrics['requests'] == 0:
            return 0
        return self.metrics['total_inference_time'] / self.metrics['requests']
```

---

## Next Steps

### After Basic Setup

1. ✅ Test with different objects
2. ✅ Test accessibility features
3. ✅ Run performance benchmarks
4. ✅ Try on different devices
5. ✅ Gather user feedback
6. ✅ Deploy to cloud

### Enhancement Roadmap

**Phase 2:** Distance estimation
**Phase 3:** Low-light enhancement
**Phase 4:** Mobile app (iOS/Android)
**Phase 5:** Multiple language support
**Phase 6:** Advanced safety features

---

## Getting Help

### Debugging

1. **Check Browser Console:** F12 → Console
2. **Check Backend Logs:** Terminal where app.py is running
3. **Use Network Tab:** See actual API requests
4. **Test API Directly:** Use curl or Postman

### Common Issues Checklist

- [ ] Flask server running? (http://localhost:5000)
- [ ] Model files downloaded? (models/ folder has 3 files)
- [ ] Camera permission granted? (Browser prompt)
- [ ] No firewall blocking port 5000? (Windows firewall)
- [ ] Python version ≥ 3.8? (python --version)
- [ ] All dependencies installed? (pip list | grep Flask)

---

## Support & Documentation

- **README.md** - Full project documentation
- **TESTING.md** - Testing procedures
- **VIVA_NOTES.md** - Interview preparation
- **Comments in code** - Detailed explanations

---

**Last Updated:** January 26, 2026

**Setup Complete! Enjoy your AI-Powered Assistive System.**

---

## Quick Command Reference

```bash
# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download models
python download_models.py

# Start backend
python app.py

# Run tests
python -m unittest test_detection.py

# Deactivate virtual environment
deactivate
```

---

**Document Version:** 1.0  
**Last Tested:** January 26, 2026  
**Maintainer:** Final Year Engineering Student
