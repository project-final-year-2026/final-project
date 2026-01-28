/**
 * TensorFlow.js COCO-SSD Object Detection
 * Browser-based real-time detection without Python backend
 */

class TFJSDetector {
  constructor() {
    this.model = null;
    this.isLoading = false;
    this.isReady = false;
    this.lastDetections = [];
  }

  async initialize() {
    if (this.isReady || this.isLoading) {
      console.log('[TFJSDetector] Already ready or loading');
      return;
    }
    
    this.isLoading = true;
    try {
      console.log('[TFJSDetector] Checking for cocoSsd availability...');
      
      if (typeof cocoSsd === 'undefined') {
        throw new Error('cocoSsd not available - TensorFlow.js models not loaded');
      }
      
      console.log('[TFJSDetector] Loading COCO-SSD model from CDN...');
      // Load the COCO-SSD model from CDN
      this.model = await cocoSsd.load();
      
      this.isReady = true;
      console.log('[TFJSDetector] Model loaded successfully!');
      console.log('[TFJSDetector] Model:', this.model);
    } catch (error) {
      console.error('[TFJSDetector] Model loading failed:', error);
      console.error('[TFJSDetector] Error details:', error.message, error.stack);
      this.isReady = false;
    } finally {
      this.isLoading = false;
    }
  }

  async detectFromCanvas(canvas) {
    if (!this.isReady || !this.model) {
      return { detections: [], error: 'Model not ready' };
    }

    try {
      const startTime = performance.now();
      
      // Run detection on the canvas using the correct COCO-SSD API
      // The method is .estimateObjects(), not .detect()
      const predictions = await this.model.estimateObjects(canvas, {
        maxDetections: 20,
        scoreThreshold: 0.5
      });

      const inferenceTime = performance.now() - startTime;

      // Convert predictions to our format
      const detections = predictions.map(pred => ({
        class: pred.class,
        confidence: parseFloat((pred.score * 100).toFixed(2)) / 100, // 0.85 format
        bbox: pred.bbox, // [x, y, width, height]
        class_id: this.getClassId(pred.class)
      }));

      this.lastDetections = detections;
      return {
        detections: detections,
        count: detections.length,
        timestamp: Date.now(),
        inferenceTime: inferenceTime
      };
    } catch (error) {
      console.error('[TFJSDetector] Detection failed:', error);
      console.error('[TFJSDetector] Model methods available:', Object.getOwnPropertyNames(this.model || {}));
      return { detections: [], error: error.message, inferenceTime: 0 };
    }
  }

  getClassId(className) {
    // Map COCO class names to IDs (simplified, most common ones)
    const classMap = {
      'person': 0,
      'bicycle': 1,
      'car': 2,
      'motorbike': 3,
      'aeroplane': 4,
      'bus': 5,
      'train': 6,
      'truck': 7,
      'boat': 8,
      'traffic light': 9,
      'fire hydrant': 10,
      'stop sign': 11,
      'parking meter': 12,
      'bench': 13,
      'cat': 14,
      'dog': 15,
      'horse': 16,
      'sheep': 17,
      'cow': 18,
      'elephant': 19,
      'bear': 20,
      'zebra': 21,
      'giraffe': 22,
      'backpack': 23,
      'umbrella': 24,
      'handbag': 25,
      'tie': 26,
      'suitcase': 27,
      'frisbee': 28,
      'skis': 29,
      'snowboard': 30,
      'sports ball': 31,
      'kite': 32,
      'baseball bat': 33,
      'baseball glove': 34,
      'skateboard': 35,
      'surfboard': 36,
      'tennis racket': 37,
      'bottle': 38,
      'wine glass': 39,
      'cup': 40,
      'fork': 41,
      'knife': 42,
      'spoon': 43,
      'bowl': 44,
      'banana': 45,
      'apple': 46,
      'sandwich': 47,
      'orange': 48,
      'broccoli': 49,
      'carrot': 50,
      'hot dog': 51,
      'pizza': 52,
      'donut': 53,
      'cake': 54,
      'chair': 55,
      'sofa': 56,
      'pottedplant': 57,
      'bed': 58,
      'diningtable': 59,
      'toilet': 60,
      'tvmonitor': 61,
      'laptop': 62,
      'mouse': 63,
      'remote': 64,
      'keyboard': 65,
      'microwave': 66,
      'oven': 67,
      'toaster': 68,
      'sink': 69,
      'refrigerator': 70,
      'book': 71,
      'clock': 72,
      'vase': 73,
      'scissors': 74,
      'teddy bear': 75,
      'hair drier': 76,
      'toothbrush': 77
    };
    
    return classMap[className.toLowerCase()] || 80;
  }
}

// Global instance
const tfDetector = new TFJSDetector();
