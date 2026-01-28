/**
 * Accessibility Features
 * Manages display modes, text size, and accessibility settings
 */

class AccessibilityManager {
    /**
     * Initialize accessibility features
     */
    constructor() {
        this.displayMode = localStorage.getItem('displayMode') || 'dark';
        this.textSize = localStorage.getItem('textSize') || 'medium';
        
        this.initializeSettings();
        this.setupAccessibilityFeatures();
        this.loadSavedSettings();
    }
    
    /**
     * Initialize accessibility settings
     */
    initializeSettings() {
        // Display Mode
        const displayModeSelect = document.getElementById('displayMode');
        if (displayModeSelect) {
            displayModeSelect.value = this.displayMode;
            displayModeSelect.addEventListener('change', (e) => {
                this.setDisplayMode(e.target.value);
            });
        }
        
        // Text Size
        const textSizeSelect = document.getElementById('textSize');
        if (textSizeSelect) {
            textSizeSelect.value = this.textSize;
            textSizeSelect.addEventListener('change', (e) => {
                this.setTextSize(e.target.value);
            });
        }
    }
    
    /**
     * Set display mode
     */
    setDisplayMode(mode) {
        const body = document.body;
        
        body.classList.remove('light-mode', 'high-contrast', 'dark-mode');
        
        switch (mode) {
            case 'light':
                body.classList.add('light-mode');
                break;
            case 'high-contrast':
                body.classList.add('high-contrast');
                break;
            case 'dark':
            default:
                body.classList.add('dark-mode');
        }
        
        this.displayMode = mode;
        localStorage.setItem('displayMode', mode);
    }
    
    /**
     * Set text size
     */
    setTextSize(size) {
        const body = document.body;
        
        body.classList.remove('text-size-small', 'text-size-medium', 'text-size-large', 'text-size-xlarge');
        
        switch (size) {
            case 'small':
                body.classList.add('text-size-small');
                break;
            case 'large':
                body.classList.add('text-size-large');
                break;
            case 'xlarge':
                body.classList.add('text-size-xlarge');
                break;
            case 'medium':
            default:
                // Medium is default
        }
        
        this.textSize = size;
        localStorage.setItem('textSize', size);
    }
    
    /**
     * Setup accessibility features
     */
    setupAccessibilityFeatures() {
        // Keyboard navigation
        this.enableKeyboardNavigation();
        
        // High contrast mode support
        this.checkColorSchemePreference();
        
        // ARIA labels
        this.enhanceAriaLabels();
    }
    
    /**
     * Enable keyboard navigation enhancements
     */
    enableKeyboardNavigation() {
        document.addEventListener('keydown', (e) => {
            // Add visual indicator for keyboard navigation
            if (e.key === 'Tab') {
                document.body.classList.add('keyboard-nav');
            }
        });
        
        document.addEventListener('mousedown', () => {
            document.body.classList.remove('keyboard-nav');
        });
        
        // Skip links
        const skipLink = document.querySelector('.skip-to-main');
        if (skipLink) {
            skipLink.addEventListener('click', (e) => {
                e.preventDefault();
                const mainContent = document.getElementById('main-content');
                if (mainContent) {
                    mainContent.focus();
                    mainContent.scrollIntoView();
                }
            });
        }
    }
    
    /**
     * Check for color scheme preferences
     */
    checkColorSchemePreference() {
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            this.setDisplayMode('dark');
        } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
            this.setDisplayMode('light');
        }
        
        // Listen for changes
        if (window.matchMedia) {
            window.matchMedia('(prefers-color-scheme: dark)').addListener((e) => {
                if (e.matches) {
                    this.setDisplayMode('dark');
                }
            });
        }
    }
    
    /**
     * Enhance ARIA labels
     */
    enhanceAriaLabels() {
        // Find all buttons without proper labels
        document.querySelectorAll('button:not([aria-label])').forEach(button => {
            const text = button.textContent || button.getAttribute('title');
            if (text && text.trim()) {
                button.setAttribute('aria-label', text.trim());
            }
        });
    }
    
    /**
     * Load saved settings
     */
    loadSavedSettings() {
        this.setDisplayMode(this.displayMode);
        this.setTextSize(this.textSize);
    }
    
    /**
     * Toggle high contrast mode
     */
    toggleHighContrast() {
        const body = document.body;
        if (body.classList.contains('high-contrast')) {
            body.classList.remove('high-contrast');
            this.displayMode = 'dark';
        } else {
            body.classList.add('high-contrast');
            this.displayMode = 'high-contrast';
        }
        localStorage.setItem('displayMode', this.displayMode);
    }
    
    /**
     * Increase text size
     */
    increaseTextSize() {
        const sizes = ['small', 'medium', 'large', 'xlarge'];
        const currentIndex = sizes.indexOf(this.textSize);
        
        if (currentIndex < sizes.length - 1) {
            this.setTextSize(sizes[currentIndex + 1]);
        }
    }
    
    /**
     * Decrease text size
     */
    decreaseTextSize() {
        const sizes = ['small', 'medium', 'large', 'xlarge'];
        const currentIndex = sizes.indexOf(this.textSize);
        
        if (currentIndex > 0) {
            this.setTextSize(sizes[currentIndex - 1]);
        }
    }
}

// Create global instance
const accessibilityManager = new AccessibilityManager();

// Keyboard shortcuts for accessibility
document.addEventListener('keydown', (e) => {
    // Ctrl + Plus: Increase text size
    if (e.ctrlKey && (e.key === '+' || e.key === '=')) {
        e.preventDefault();
        accessibilityManager.increaseTextSize();
    }
    
    // Ctrl + Minus: Decrease text size
    if (e.ctrlKey && e.key === '-') {
        e.preventDefault();
        accessibilityManager.decreaseTextSize();
    }
    
    // Ctrl + Alt + H: Toggle high contrast
    if (e.ctrlKey && e.altKey && e.key === 'h') {
        e.preventDefault();
        accessibilityManager.toggleHighContrast();
    }
});
