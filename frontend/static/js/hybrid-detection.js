/**
 * Hybrid Detection System
 * Primary: TensorFlow.js (browser-based)
 * Fallback: Flask backend API (Python YOLOv8)
 */

class HybridDetectionSystem {
  constructor() {
    this.useBrowser = false; // Start with browser
    this.useBackend = false;
    this.modelReady = false;
    // FIX: Windows localhost IPv6 issue - use explicit IPv4
    this.backendUrl = 'http://127.0.0.1:5000';
  }

  /**
   * Try to use TensorFlow.js first, fall back to backend
   */
  async initialize() {
    console.log('[HybridDetection] Initializing detection...');
    
    // Skip TensorFlow.js for now - go straight to proven Python backend
    console.log('[HybridDetection] Using Python backend (more reliable)');
    this.useBackend = true;
    this.modelReady = true;
    return true;
  }

  /**
   * Run detection using best available method
   */
  async detect(canvas) {
    if (!this.modelReady) return { detections: [], error: 'Not initialized' };

    try {
      if (this.useBrowser) {
        // Use TensorFlow.js
        return await tfDetector.detectFromCanvas(canvas);
      } else if (this.useBackend) {
        // Use Flask backend
        return await this.detectViaBackend(canvas);
      }
    } catch (error) {
      console.error('[HybridDetection] Detection failed:', error);
      // Try backend as last resort
      if (!this.useBackend) {
        this.useBackend = true;
        return this.detectViaBackend(canvas);
      }
    }

    return { detections: [], error: 'Detection failed' };
  }

  /**
   * Detect using Flask backend API
   */
  async detectViaBackend(canvas) {
    try {
      const imageData = canvas.toDataURL('image/jpeg', 0.7);
      
      const response = await fetch(`${this.backendUrl}/api/detect`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image: imageData })
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const result = await response.json();
      
      if (result.success) {
        return {
          detections: result.detections || [],
          count: (result.detections || []).length,
          timestamp: Date.now(),
          inferenceTime: result.inference_time || 0,
          source: 'backend'
        };
      }

      return { detections: [], error: result.error };

    } catch (error) {
      console.error('[HybridDetection] Backend detection failed:', error);
      return { detections: [], error: error.message };
    }
  }
}

// Global instance
const hybridDetector = new HybridDetectionSystem();
