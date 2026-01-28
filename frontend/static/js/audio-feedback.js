/**
 * Audio Feedback System using Web Speech API
 * 
 * Provides text-to-speech announcements for detected objects
 * Browser-native implementation (no external API required)
 */

class AudioFeedback {
    /**
     * Initialize the audio feedback system
     */
    constructor() {
        this.synth = window.speechSynthesis;
        this.enabled = true;
        this.speechRate = 1.0;
        this.volume = 1.0;
        this.lastAnnouncedObjects = [];
        this.announcementHistory = [];
        this.lastAnnouncementTime = 0;
        this.announcementDelay = 2000; // milliseconds
        
        this.initializeEventListeners();
    }
    
    /**
     * Initialize event listeners for audio controls
     */
    initializeEventListeners() {
        // Audio toggle
        const audioToggle = document.getElementById('audioToggle');
        if (audioToggle) {
            audioToggle.addEventListener('change', (e) => {
                this.enabled = e.target.checked;
                console.log(`Audio feedback ${this.enabled ? 'enabled' : 'disabled'}`);
            });
        }
        
        // Speech rate control
        const speechRateSlider = document.getElementById('speechRate');
        if (speechRateSlider) {
            speechRateSlider.addEventListener('input', (e) => {
                this.speechRate = parseFloat(e.target.value);
                document.getElementById('speechRateValue').textContent = 
                    this.speechRate.toFixed(1) + 'x';
            });
        }
        
        // Volume control
        const volumeControl = document.getElementById('volumeControl');
        if (volumeControl) {
            volumeControl.addEventListener('input', (e) => {
                this.volume = parseFloat(e.target.value) / 100;
                document.getElementById('volumeValue').textContent = 
                    e.target.value + '%';
            });
        }
        
        // Test audio button
        const testAudioBtn = document.getElementById('testAudioBtn');
        if (testAudioBtn) {
            testAudioBtn.addEventListener('click', () => {
                this.testAudio();
            });
        }
    }
    
    /**
     * Announce detected objects
     * Only announces if different from last announcement or enough time has passed
     */
    announceDetections(detections) {
        if (!this.enabled || !detections || detections.length === 0) {
            return;
        }
        
        // Check if enough time has passed since last announcement
        const now = Date.now();
        if (now - this.lastAnnouncementTime < this.announcementDelay) {
            return;
        }
        
        // Get object names
        const objectNames = detections.map(d => d.class);
        
        // Check if objects have changed
        if (this.hasObjectsChanged(objectNames)) {
            this.speak(objectNames);
            this.lastAnnouncedObjects = objectNames;
            this.lastAnnouncementTime = now;
            
            // Add to history
            this.addToHistory(objectNames);
        }
    }
    
    /**
     * Check if detected objects have changed
     */
    hasObjectsChanged(newObjects) {
        if (this.lastAnnouncedObjects.length !== newObjects.length) {
            return true;
        }
        
        const lastSet = new Set(this.lastAnnouncedObjects);
        const newSet = new Set(newObjects);
        
        return lastSet.size !== newSet.size || 
               [...lastSet].some(obj => !newSet.has(obj));
    }
    
    /**
     * Speak the announced text
     */
    speak(objectNames) {
        // Cancel any ongoing speech
        this.synth.cancel();
        
        // Create announcement text
        const uniqueObjects = [...new Set(objectNames)];
        let text;
        
        if (uniqueObjects.length === 1) {
            text = `Detected ${uniqueObjects[0]}`;
        } else if (uniqueObjects.length === 2) {
            text = `Detected ${uniqueObjects[0]} and ${uniqueObjects[1]}`;
        } else {
            // For more than 2 objects, announce first few
            const announced = uniqueObjects.slice(0, 3).join(', ');
            const remaining = uniqueObjects.length > 3 
                ? ` and ${uniqueObjects.length - 3} more objects` 
                : '';
            text = `Detected ${announced}${remaining}`;
        }
        
        // Create speech utterance
        const utterance = new SpeechSynthesisUtterance(text);
        
        // Configure speech parameters
        utterance.rate = this.speechRate;
        utterance.volume = this.volume;
        utterance.pitch = 1.0;
        
        // Add event handlers
        utterance.onstart = () => {
            console.log('Speech started:', text);
        };
        
        utterance.onerror = (event) => {
            console.error('Speech error:', event.error);
        };
        
        utterance.onend = () => {
            console.log('Speech ended');
        };
        
        // Speak
        this.synth.speak(utterance);
    }
    
    /**
     * Add announcement to history
     */
    addToHistory(objectNames) {
        const timestamp = new Date().toLocaleTimeString();
        const announcement = {
            time: timestamp,
            objects: objectNames,
            text: this.generateAnnouncementText(objectNames)
        };
        
        this.announcementHistory.unshift(announcement);
        
        // Keep only last 10 announcements
        if (this.announcementHistory.length > 10) {
            this.announcementHistory.pop();
        }
        
        // Update UI
        this.updateAnnouncementUI();
    }
    
    /**
     * Generate announcement text
     */
    generateAnnouncementText(objectNames) {
        const uniqueObjects = [...new Set(objectNames)];
        
        if (uniqueObjects.length === 1) {
            return `Detected ${uniqueObjects[0]}`;
        } else if (uniqueObjects.length === 2) {
            return `Detected ${uniqueObjects[0]} and ${uniqueObjects[1]}`;
        } else {
            return `Detected ${uniqueObjects.slice(0, 2).join(', ')} and ${uniqueObjects.length - 2} more`;
        }
    }
    
    /**
     * Update announcement UI
     */
    updateAnnouncementUI() {
        const announcedList = document.getElementById('announcedList');
        if (!announcedList) return;
        
        if (this.announcementHistory.length === 0) {
            announcedList.innerHTML = '<p class="empty-state">No announcements yet</p>';
            return;
        }
        
        announcedList.innerHTML = this.announcementHistory
            .map(announcement => `
                <div class="announced-item">
                    <strong>${announcement.time}:</strong> ${announcement.text}
                </div>
            `)
            .join('');
    }
    
    /**
     * Test audio functionality
     */
    testAudio() {
        this.synth.cancel();
        
        const utterance = new SpeechSynthesisUtterance(
            'Audio feedback system is working correctly. System ready for object detection.'
        );
        
        utterance.rate = this.speechRate;
        utterance.volume = this.volume;
        utterance.pitch = 1.0;
        
        this.synth.speak(utterance);
    }
    
    /**
     * Stop all audio
     */
    stopAudio() {
        this.synth.cancel();
    }
}

// Create global instance
const audioFeedback = new AudioFeedback();
