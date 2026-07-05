/**
 * Font Awesome Icon Loader
 * Ensures Font Awesome icons load correctly with multiple CDN fallbacks
 */

(function() {
    'use strict';
    
    // Wait for DOM to be ready
    function ready(fn) {
        if (document.readyState !== 'loading') {
            fn();
        } else {
            document.addEventListener('DOMContentLoaded', fn);
        }
    }
    
    // Test if Font Awesome is loaded
    function testFontAwesome() {
        return new Promise(function(resolve) {
            const testEl = document.createElement('i');
            testEl.className = 'fas fa-check-circle';
            testEl.style.position = 'absolute';
            testEl.style.visibility = 'hidden';
            testEl.style.left = '-9999px';
            testEl.style.fontSize = '16px';
            document.body.appendChild(testEl);
            
            setTimeout(function() {
                const style = window.getComputedStyle(testEl, ':before');
                const fontFamily = style.getPropertyValue('font-family');
                const content = style.getPropertyValue('content');
                
                const isLoaded = (fontFamily.includes('Font Awesome') || 
                                fontFamily.includes('FontAwesome')) && 
                                (content !== 'none' && content !== '');
                
                document.body.removeChild(testEl);
                resolve(isLoaded);
            }, 200);
        });
    }
    
    // Load additional Font Awesome CDN if needed
    function loadFontAwesomeFallback() {
        const existing = document.getElementById('font-awesome-emergency');
        if (!existing) {
            const link = document.createElement('link');
            link.id = 'font-awesome-emergency';
            link.rel = 'stylesheet';
            link.href = 'https://use.fontawesome.com/releases/v6.5.1/css/all.css';
            link.crossOrigin = 'anonymous';
            link.onload = function() {
                console.log('Loaded Font Awesome from use.fontawesome.com');
            };
            document.head.appendChild(link);
        }
    }
    
    // Main initialization
    ready(function() {
        // Wait for fonts to potentially load
        setTimeout(function() {
            testFontAwesome().then(function(isLoaded) {
                if (!isLoaded) {
                    console.warn('Font Awesome not detected, loading fallback...');
                    loadFontAwesomeFallback();
                    
                    // Check again after fallback loads
                    setTimeout(function() {
                        testFontAwesome().then(function(stillNotLoaded) {
                            if (!stillNotLoaded) {
                                console.error('Font Awesome failed to load from all CDN sources');
                                console.log('Please check your network connection or firewall settings');
                            } else {
                                console.log('Font Awesome loaded successfully from fallback');
                            }
                        });
                    }, 1000);
                } else {
                    console.log('Font Awesome loaded successfully');
                }
            });
        }, 500);
        
        // Also check when fonts are ready
        if (typeof document.fonts !== 'undefined') {
            document.fonts.ready.then(function() {
                testFontAwesome().then(function(isLoaded) {
                    if (!isLoaded) {
                        loadFontAwesomeFallback();
                    }
                });
            });
        }
    });
})();
