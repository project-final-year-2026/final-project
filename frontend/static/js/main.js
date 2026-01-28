/**
 * Main Application Initialization
 * Handles startup and integration of all components
 */

class Application {
    /**
     * Initialize the application
     */
    constructor() {
        this.initialized = false;
        this.init();
    }
    
    /**
     * Initialize application
     */
    async init() {
        console.log('Initializing AI-Powered Assistive System...');
        
        try {
            // Check browser compatibility
            this.checkBrowserCompatibility();
            
            // Initialize components
            this.setupConsoleLogging();
            this.setupErrorHandling();
            this.setupNetworkStatus();
            
            // Announce application ready
            this.announceReady();
            
            console.log('✓ Application initialized successfully');
            this.initialized = true;
            
        } catch (error) {
            console.error('Initialization error:', error);
            this.showErrorMessage('Failed to initialize application');
        }
    }
    
    /**
     * Check browser compatibility
     */
    checkBrowserCompatibility() {
        const required = {
            getUserMedia: navigator.mediaDevices && navigator.mediaDevices.getUserMedia,
            speechSynthesis: window.speechSynthesis,
            canvas: document.createElement('canvas').getContext('2d'),
            fetch: typeof fetch !== 'undefined'
        };
        
        const missing = Object.entries(required)
            .filter(([_, available]) => !available)
            .map(([feature, _]) => feature);
        
        if (missing.length > 0) {
            console.warn('Missing features:', missing);
            console.warn('Some features may not work properly');
        } else {
            console.log('✓ All required browser features available');
        }
    }
    
    /**
     * Setup console logging enhancements
     */
    setupConsoleLogging() {
        const originalLog = console.log;
        const originalError = console.error;
        const originalWarn = console.warn;
        
        console.log = (...args) => {
            originalLog('%c[LOG]', 'color: #0066cc; font-weight: bold;', ...args);
        };
        
        console.error = (...args) => {
            originalError('%c[ERROR]', 'color: #cc0000; font-weight: bold;', ...args);
        };
        
        console.warn = (...args) => {
            originalWarn('%c[WARN]', 'color: #ff9900; font-weight: bold;', ...args);
        };
    }
    
    /**
     * Setup error handling
     */
    setupErrorHandling() {
        window.addEventListener('error', (event) => {
            console.error('Uncaught error:', event.error);
            this.showErrorMessage('An unexpected error occurred');
        });
        
        window.addEventListener('unhandledrejection', (event) => {
            console.error('Unhandled promise rejection:', event.reason);
            this.showErrorMessage('An unexpected error occurred');
        });
    }
    
    /**
     * Setup network status monitoring
     */
    setupNetworkStatus() {
        window.addEventListener('online', () => {
            console.log('Network: Online');
            this.updateNetworkStatus('online');
        });
        
        window.addEventListener('offline', () => {
            console.error('Network: Offline');
            this.updateNetworkStatus('offline');
        });
        
        // Check initial status
        if (!navigator.onLine) {
            this.updateNetworkStatus('offline');
        }
    }
    
    /**
     * Update network status
     */
    updateNetworkStatus(status) {
        const statusText = document.getElementById('statusText');
        if (!statusText) return;
        
        if (status === 'offline') {
            statusText.textContent = 'Network: Offline - Some features may not work';
        }
    }
    
    /**
     * Show error message
     */
    showErrorMessage(message) {
        const mainContent = document.querySelector('.main-content');
        if (!mainContent) return;
        
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.setAttribute('role', 'alert');
        errorDiv.textContent = message;
        
        mainContent.insertBefore(errorDiv, mainContent.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }
    
    /**
     * Announce application ready
     */
    announceReady() {
        if (audioFeedback) {
            // Small delay to ensure audio system is ready
            setTimeout(() => {
                audioFeedback.speak(['Application loaded and ready for use']);
            }, 500);
        }
    }
    
    /**
     * Get application info
     */
    getInfo() {
        return {
            name: 'AI-Powered Assistive System for Visually Impaired',
            version: '1.0.0',
            model: 'YOLOv8',
            dataset: 'MS COCO',
            initialized: this.initialized,
            timestamp: new Date().toISOString()
        };
    }
}

// Initialize application when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new Application();
});

// Handle page unload
window.addEventListener('beforeunload', () => {
    if (detectionSystem && detectionSystem.isRunning) {
        detectionSystem.stopCamera();
    }
    if (audioFeedback) {
        audioFeedback.stopAudio();
    }
});

// Prevent accidental page closure during detection
window.addEventListener('beforeunload', (event) => {
    if (detectionSystem && detectionSystem.isRunning) {
        event.preventDefault();
        event.returnValue = '';
        return '';
    }
});

// Service worker registration for offline support (optional)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        // Service worker registration can be added here for offline support
        // navigator.serviceWorker.register('/sw.js').catch(err => {
        //     console.log('Service worker registration failed:', err);
        // });
    });
}
