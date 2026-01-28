/**
 * Real-Time Object Detection System
 * Handles webcam streaming and communication with backend
 */

class ObjectDetectionSystem {
    /**
     * Initialize the detection system
     */
    constructor() {
        this.video = document.getElementById('webcam');
        this.canvas = document.getElementById('canvas');
        this.ctx = this.canvas.getContext('2d');
        
        this.isRunning = false;
        this.currentDetections = [];
        this.frameCount = 0;
        this.detectionFPS = 0;
        
        this.confidenceThreshold = 0.5;
        this.announcementFrequency = 2;
        
        console.log('[ObjectDetectionSystem] Initialized');
        console.log('[ObjectDetectionSystem] TensorFlow.js available:', typeof tfDetector !== 'undefined');
        console.log('[ObjectDetectionSystem] Hybrid detector available:', typeof hybridDetector !== 'undefined');
        console.log('[ObjectDetectionSystem] Audio available:', typeof audioFeedback !== 'undefined');
        
        this.initializeEventListeners();
        this.checkCameraPermissions();
    }
    
    /**
     * Initialize event listeners
     */
    initializeEventListeners() {
        const startBtn = document.getElementById('startBtn');
        const stopBtn = document.getElementById('stopBtn');
        const captureBtn = document.getElementById('captureBtn');
        const confidenceSlider = document.getElementById('confidenceSlider');
        const announcementFreqInput = document.getElementById('announcementFrequency');
        
        if (startBtn) {
            startBtn.addEventListener('click', () => this.startCamera());
        }
        
        if (stopBtn) {
            stopBtn.addEventListener('click', () => this.stopCamera());
        }
        
        if (captureBtn) {
            captureBtn.addEventListener('click', () => this.captureScreenshot());
        }
        
        if (confidenceSlider) {
            confidenceSlider.addEventListener('input', (e) => {
                this.confidenceThreshold = parseFloat(e.target.value);
                document.getElementById('confidenceValue').textContent = 
                    Math.round(this.confidenceThreshold * 100) + '%';
            });
        }
        
        if (announcementFreqInput) {
            announcementFreqInput.addEventListener('change', (e) => {
                this.announcementFrequency = parseInt(e.target.value) || 2;
                if (audioFeedback) {
                    audioFeedback.announcementDelay = this.announcementFrequency * 1000;
                }
            });
        }
    }
    
    /**
     * Check for camera permissions
     */
    async checkCameraPermissions() {
        try {
            const permissions = await navigator.permissions.query({ name: 'camera' });
            
            permissions.addEventListener('change', () => {
                if (permissions.state === 'denied') {
                    this.updateStatus('Camera access denied', 'error');
                }
            });
        } catch (error) {
            // Permissions API might not be supported
            console.log('Permissions API not fully supported');
        }
    }
    
    /**
     * Start camera and begin detection
     */
    async startCamera() {
        try {
            console.log('[startCamera] Starting...');
            this.updateStatus('Requesting camera access...', 'connecting');
            
            // Request camera access
            const stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 640 },
                    height: { ideal: 480 },
                    facingMode: 'user'
                },
                audio: false
            });
            
            console.log('[startCamera] Camera stream obtained');
            
            // Set video source
            this.video.srcObject = stream;
            
            // Wait for video to load
            await new Promise((resolve) => {
                this.video.onloadedmetadata = () => {
                    console.log('[startCamera] Video metadata loaded');
                    // Set canvas to match video dimensions for proper bounding box mapping
                    this.canvas.width = this.video.videoWidth;
                    this.canvas.height = this.video.videoHeight;
                    console.log(`[startCamera] Canvas set to ${this.canvas.width}x${this.canvas.height}`);
                    resolve();
                };
            });
            
            // Play video
            this.video.play();
            console.log('[startCamera] Video playing');
            
            this.isRunning = true;
            this.updateUI(true);
            this.updateStatus('Camera active - Detection running', 'connected');
            
            // Start detection loop
            console.log('[startCamera] Starting detection loop...');
            this.detectionLoop();
            
        } catch (error) {
            console.error('Camera access error:', error);
            this.updateStatus(`Camera error: ${error.message}`, 'error');
            this.updateUI(false);
        }
    }
    
    /**
     * Stop camera and detection
     */
    stopCamera() {
        this.isRunning = false;
        
        // Stop all tracks
        if (this.video.srcObject) {
            this.video.srcObject.getTracks().forEach(track => track.stop());
            this.video.srcObject = null;
        }
        
        // Stop audio
        if (audioFeedback) {
            audioFeedback.stopAudio();
        }
        
        // Clear canvas
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        this.updateUI(false);
        this.updateStatus('Camera stopped', 'idle');
        this.updateDetectionInfo('Camera stopped. Click "Start Camera" to begin.');
    }
    
    /**
     * Main detection loop - Uses Hybrid detection (browser or backend)
     */
    async detectionLoop() {
        console.log('[detectionLoop] Starting detection loop');
        
        // Initialize detection system (browser first, then backend fallback)
        if (!hybridDetector.modelReady) {
            console.log('[detectionLoop] Model not ready, initializing...');
            this.updateStatus('Loading AI Model...', 'loading');
            await hybridDetector.initialize();
            if (!hybridDetector.modelReady) {
                this.updateStatus('Model initialization failed', 'error');
                console.error('[detectionLoop] Model initialization failed');
                return;
            }
            const detectionMode = hybridDetector.useBrowser ? 'Browser (TensorFlow.js)' : 'Backend (Python)';
            this.updateStatus(`AI Ready - Using ${detectionMode}`, 'success');
            console.log('[detectionLoop] Using:', detectionMode);
        }

        let lastAnnouncementTime = 0;
        let detectionFrameCount = 0;

        const runDetectionCycle = async () => {
            if (!this.isRunning) {
                console.log('[runDetectionCycle] Stopping (isRunning=false)');
                return;
            }
            
            try {
                // Capture frame from video IMMEDIATELY
                this.ctx.drawImage(this.video, 0, 0, this.canvas.width, this.canvas.height);
                
                // Run detection using hybrid system (non-blocking)
                const result = await hybridDetector.detect(this.canvas);
                
                if (result && result.detections) {
                    // Filter by confidence threshold
                    const detections = result.detections.filter(d => d.confidence >= this.confidenceThreshold);
                    
                    this.currentDetections = detections;
                    this.frameCount++;
                    detectionFrameCount++;
                    
                    // Update UI
                    this.updateDetectionResults({ 
                        detections: detections,
                        count: detections.length,
                        timestamp: result.timestamp 
                    });
                    
                    // Update statistics
                    this.updateStatistics({
                        detections: detections,
                        frameCount: this.frameCount,
                        inference_time: result.inferenceTime || 0,
                        total_objects: detections.length
                    });
                    
                    // INSTANT announcement for any detected objects
                    const now = Date.now();
                    
                    // Announce detections or nothing
                    const objectNames = detections.length > 0 
                        ? detections.map(d => d.class).join(', ')
                        : 'Nothing';
                    
                    if ((now - lastAnnouncementTime) >= 1000) { // 1 second minimum between announcements
                        if (audioFeedback && audioFeedback.enabled) {
                            console.log('[runDetectionCycle] Announcing:', objectNames);
                            if (detections.length > 0) {
                                audioFeedback.speak(detections.map(d => d.class));
                            } else {
                                // Only announce nothing occasionally
                                if (detectionFrameCount % 60 === 0) {
                                    console.log('[runDetectionCycle] Scanning... no objects');
                                }
                            }
                        }
                        lastAnnouncementTime = now;
                    }
                    
                    // Draw bounding boxes on canvas IMMEDIATELY
                    this.drawBoundingBoxes(detections);
                    
                    if (detectionFrameCount % 30 === 0) {
                        const source = result.source || 'unknown';
                        console.log(`[runDetectionCycle] Source: ${source}, Detections: ${detections.length}, Frame: ${detectionFrameCount}`);
                    }
                } else {
                    console.warn('[runDetectionCycle] No result from detection', result);
                }
                
            } catch (error) {
                console.error('[runDetectionCycle] Detection error:', error);
                this.updateStatus('Detection Error: ' + error.message, 'error');
            }
            
            // Continue loop - use requestAnimationFrame for smooth 60 FPS
            if (this.isRunning) {
                requestAnimationFrame(runDetectionCycle);
            }
        };
        
        // Start the detection cycle
        console.log('[detectionLoop] Starting detection cycle');
        runDetectionCycle();
    }
    
    /**
     * Draw bounding boxes on canvas overlay
     */
    drawBoundingBoxes(detections) {
        // Safety check
        if (!detections || !Array.isArray(detections)) {
            return;
        }
        
        if (detections.length === 0) {
            return;  // Nothing to draw
        }
        
        // Use bright green for visibility
        this.ctx.strokeStyle = '#00FF00';
        this.ctx.lineWidth = 3;
        this.ctx.font = 'bold 18px Arial';
        this.ctx.fillStyle = '#00FF00';
        
        detections.forEach((detection, idx) => {
            // Safety check for bbox
            if (!detection || !detection.bbox || !Array.isArray(detection.bbox)) {
                console.warn('[drawBoundingBoxes] Invalid detection:', detection);
                return;
            }
            
            const [x, y, width, height] = detection.bbox;
            
            // Validate coordinates
            if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(width) || !Number.isFinite(height)) {
                console.warn('[drawBoundingBoxes] Invalid coordinates:', {x, y, width, height});
                return;
            }
            
            // Draw bright green rectangle
            this.ctx.strokeStyle = '#00FF00';
            this.ctx.lineWidth = 3;
            this.ctx.strokeRect(x, y, width, height);
            
            // Draw label with black background
            const label = `${detection.class} ${(detection.confidence * 100).toFixed(0)}%`;
            const textMetrics = this.ctx.measureText(label);
            const textHeight = 24;
            
            // Background for text
            this.ctx.fillStyle = '#000000';
            this.ctx.globalAlpha = 0.8;
            this.ctx.fillRect(x, y - textHeight - 4, textMetrics.width + 8, textHeight);
            this.ctx.globalAlpha = 1.0;
            
            // White text
            this.ctx.fillStyle = '#FFFFFF';
            this.ctx.fillText(label, x + 4, y - 6);
            
            console.log(`[drawBoundingBoxes] Drew box ${idx + 1}: ${label} at [${x}, ${y}, ${width}, ${height}]`);
        });
    }
    
    /**
     * Display annotated image from backend
     */
    displayAnnotatedImage(annotatedImageData) {
        // Create temporary canvas for display
        const img = new Image();
        img.onload = () => {
            // Could display on a secondary canvas if needed
            // For now, we rely on the video stream with canvas overlay
        };
        img.src = annotatedImageData;
    }
    
    /**
     * Update detection results UI
     */
    updateDetectionResults(response) {
        const objectsList = document.getElementById('objectsList');
        const detectionInfo = document.getElementById('detectionInfo');
        
        if (!objectsList) return;
        
        const detections = response.detections || [];
        
        if (detections.length === 0) {
            objectsList.innerHTML = '<p class="empty-state">Scanning... No objects detected yet.</p>';
            this.updateDetectionInfo('Scanning for objects...');
            return;
        }
        
        // Group detections by class name
        const grouped = {};
        detections.forEach(detection => {
            if (!grouped[detection.class]) {
                grouped[detection.class] = [];
            }
            grouped[detection.class].push(detection);
        });
        
        // Generate HTML
        let html = '';
        Object.entries(grouped).forEach(([className, items]) => {
            const avgConfidence = items.reduce((sum, item) => sum + item.confidence, 0) / items.length;
            const confidencePercent = Math.round(avgConfidence * 100);
            
            html += `
                <div class="object-card">
                    <div class="object-name">${this.formatClassName(className)}</div>
                    <div class="object-confidence">
                        <span class="confidence-label">Confidence:</span>
                        <span class="confidence-value">${confidencePercent}%</span>
                    </div>
                    <div class="confidence-bar">
                        <div class="confidence-fill" style="width: ${confidencePercent}%"></div>
                    </div>
                    <div class="confidence-label" style="margin-top: 8px;">
                        Instances: ${items.length}
                    </div>
                </div>
            `;
        });
        
        objectsList.innerHTML = html;
        
        // Update detection info
        const objectCount = detections.length;
        const uniqueClasses = Object.keys(grouped).length;
        this.updateDetectionInfo(
            `Detected ${objectCount} object${objectCount !== 1 ? 's' : ''} ` +
            `(${uniqueClasses} class${uniqueClasses !== 1 ? 'es' : ''})`
        );
    }
    
    /**
     * Format class name for display
     */
    formatClassName(className) {
        // Capitalize and add spaces before capitals
        return className
            .charAt(0).toUpperCase() + className.slice(1)
            .replace(/([A-Z])/g, ' $1')
            .trim();
    }
    
    /**
     * Update statistics display
     */
    updateStatistics(response) {
        const fpsStat = document.getElementById('fpsStat');
        const inferenceStat = document.getElementById('inferenceStat');
        const totalObjectsStat = document.getElementById('totalObjectsStat');
        const totalFramesStat = document.getElementById('totalFramesStat');
        
        if (fpsStat) fpsStat.textContent = (response.fps || 0).toFixed(2);
        if (inferenceStat) inferenceStat.textContent = (response.inference_time || 0).toFixed(2) + 'ms';
        if (totalObjectsStat) totalObjectsStat.textContent = response.total_objects || 0;
        if (totalFramesStat) totalFramesStat.textContent = this.frameCount;
    }
    
    /**
     * Update detection info display
     */
    updateDetectionInfo(message) {
        const detectionInfo = document.getElementById('detectionInfo');
        if (detectionInfo) {
            detectionInfo.innerHTML = `<p class="info-text">${message}</p>`;
        }
    }
    
    /**
     * Capture screenshot
     */
    captureScreenshot() {
        if (!this.isRunning) {
            alert('Camera is not running');
            return;
        }
        
        // Create download link
        const link = document.createElement('a');
        link.href = this.canvas.toDataURL('image/png');
        link.download = `detection_${new Date().getTime()}.png`;
        link.click();
        
        // Announce capture
        if (audioFeedback) {
            audioFeedback.speak(['Screenshot captured']);
        }
    }
    
    /**
     * Update UI button states
     */
    updateUI(isRunning) {
        const startBtn = document.getElementById('startBtn');
        const stopBtn = document.getElementById('stopBtn');
        const captureBtn = document.getElementById('captureBtn');
        
        if (startBtn) startBtn.disabled = isRunning;
        if (stopBtn) stopBtn.disabled = !isRunning;
        if (captureBtn) captureBtn.disabled = !isRunning;
    }
    
    /**
     * Update status indicator
     */
    updateStatus(message, status) {
        const statusText = document.getElementById('statusText');
        const statusLight = document.getElementById('statusLight');
        
        if (statusText) statusText.textContent = message;
        if (statusLight) {
            statusLight.classList.remove('connected', 'error');
            if (status === 'connected') {
                statusLight.classList.add('connected');
            } else if (status === 'error') {
                statusLight.classList.add('error');
            }
        }
    }
}

// Create global instance
const detectionSystem = new ObjectDetectionSystem();
