"""
Convert Bootstrap Icons to Font Awesome Icons
Replaces all bi-* classes with Font Awesome equivalents
"""
import os
import re
from pathlib import Path

# Bootstrap Icons to Font Awesome mapping
ICON_MAPPING = {
    'bi-mortarboard-fill': 'fas fa-graduation-cap',
    'bi-mortarboard': 'fas fa-graduation-cap',
    'bi-list': 'fas fa-bars',
    'bi-bar-chart-fill': 'fas fa-chart-bar',
    'bi-briefcase-fill': 'fas fa-briefcase',
    'bi-file-text': 'fas fa-file-alt',
    'bi-person-fill': 'fas fa-user',
    'bi-person': 'fas fa-user',
    'bi-people-fill': 'fas fa-users',
    'bi-building': 'fas fa-building',
    'bi-graph-up-arrow': 'fas fa-chart-line',
    'bi-graph-up': 'fas fa-chart-line',
    'bi-envelope-fill': 'fas fa-envelope',
    'bi-envelope': 'fas fa-envelope',
    'bi-box-arrow-right': 'fas fa-sign-out-alt',
    'bi-lock-fill': 'fas fa-lock',
    'bi-lock': 'fas fa-lock',
    'bi-plus-circle-fill': 'fas fa-plus-circle',
    'bi-plus-circle': 'fas fa-plus-circle',
    'bi-calendar-event': 'fas fa-calendar',
    'bi-calendar': 'fas fa-calendar',
    'bi-search': 'fas fa-search',
    'bi-pencil-fill': 'fas fa-pencil-alt',
    'bi-pencil': 'fas fa-pencil-alt',
    'bi-bullseye': 'fas fa-bullseye',
    'bi-telephone-fill': 'fas fa-phone',
    'bi-telephone': 'fas fa-phone',
    'bi-check-circle-fill': 'fas fa-check-circle',
    'bi-check-circle': 'fas fa-check-circle',
    'bi-check': 'fas fa-check',
    'bi-clipboard-check': 'fas fa-clipboard-check',
    'bi-geo-alt-fill': 'fas fa-map-marker-alt',
    'bi-geo-alt': 'fas fa-map-marker-alt',
    'bi-download': 'fas fa-download',
    'bi-upload': 'fas fa-upload',
    'bi-lightbulb-fill': 'fas fa-lightbulb',
    'bi-lightbulb': 'fas fa-lightbulb',
    'bi-lightning-charge-fill': 'fas fa-bolt',
    'bi-lightning-charge': 'fas fa-bolt',
    'bi-robot': 'fas fa-robot',
    'bi-compass': 'fas fa-compass',
    'bi-shield-lock-fill': 'fas fa-shield-alt',
    'bi-shield-lock': 'fas fa-shield-alt',
    'bi-rocket-takeoff-fill': 'fas fa-rocket',
    'bi-rocket-takeoff': 'fas fa-rocket',
    'bi-pin-map-fill': 'fas fa-map-pin',
    'bi-pin-map': 'fas fa-map-pin',
    'bi-inbox': 'fas fa-inbox',
    'bi-hand-thumbs-up': 'fas fa-thumbs-up',
    'bi-bell': 'fas fa-bell',
    'bi-bell-slash': 'fas fa-bell-slash',
    'bi-info-circle': 'fas fa-info-circle',
    'bi-exclamation-triangle': 'fas fa-exclamation-triangle',
    'bi-x-circle': 'fas fa-times-circle',
    'bi-x': 'fas fa-times',
    'bi-clock-history': 'fas fa-clock',
    'bi-speedometer2': 'fas fa-tachometer-alt',
    'bi-speedometer': 'fas fa-tachometer-alt',
    'bi-person-circle': 'fas fa-user-circle',
    'bi-award': 'fas fa-award',
    'bi-tags': 'fas fa-tags',
    'bi-send': 'fas fa-paper-plane',
    'bi-file-earmark-text': 'fas fa-file-alt',
    'bi-file-earmark': 'fas fa-file',
    'bi-download': 'fas fa-download',
    'bi-upload': 'fas fa-upload',
    'bi-house-door': 'fas fa-home',
    'bi-arrow-left': 'fas fa-arrow-left',
    'bi-arrow-clockwise': 'fas fa-sync-alt',
    'bi-bug': 'fas fa-bug',
    'bi-lightbulb': 'fas fa-lightbulb',
    'bi-shield-x': 'fas fa-shield-alt',
    'bi-file-earmark-x': 'fas fa-file-alt',
    'bi-mortarboard-fill': 'fas fa-graduation-cap',
}

def convert_icons_in_file(file_path):
    """Convert Bootstrap Icons to Font Awesome in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        replacements = 0
        
        # Replace all Bootstrap Icon classes with Font Awesome
        for bi_class, fa_classes in ICON_MAPPING.items():
            # Pattern to match class="...bi-class..." or class='...bi-class...'
            patterns = [
                (rf'class="([^"]*\b){re.escape(bi_class)}(\b[^"]*)"', 
                 rf'class="\1{fa_classes}\2"'),
                (rf"class='([^']*\b){re.escape(bi_class)}(\b[^']*)'", 
                 rf"class='\1{fa_classes}\2'"),
                (rf'className="([^"]*\b){re.escape(bi_class)}(\b[^"]*)"', 
                 rf'className="\1{fa_classes}\2"'),
            ]
            
            for pattern, replacement in patterns:
                matches = len(re.findall(pattern, content))
                if matches > 0:
                    content = re.sub(pattern, replacement, content)
                    replacements += matches
        
        # Also replace standalone bi- classes
        for bi_class, fa_classes in ICON_MAPPING.items():
            # Replace <i class="bi-class"> with <i class="fa-classes">
            pattern = rf'<i\s+class=["\']([^"\']*\b)?{re.escape(bi_class)}(\b[^"\']*)?["\']'
            replacement = f'<i class="{fa_classes}'
            matches = len(re.findall(pattern, content))
            if matches > 0:
                content = re.sub(pattern, replacement, content)
                replacements += matches
        
        if replacements > 0:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[OK] {file_path}: Converted {replacements} icons")
            return replacements
        else:
            print(f"[SKIP] {file_path}: No Bootstrap Icons found")
            return 0
    except Exception as e:
        print(f"[ERROR] Error processing {file_path}: {e}")
        return 0

def main():
    """Main function to process all template files"""
    templates_dir = Path('templates')
    
    if not templates_dir.exists():
        print("ERROR: Templates directory not found!")
        return
    
    total_replacements = 0
    files_processed = 0
    
    # Process all HTML files in templates directory
    for html_file in templates_dir.rglob('*.html'):
        replacements = convert_icons_in_file(html_file)
        total_replacements += replacements
        if replacements > 0:
            files_processed += 1
    
    print(f"\n{'='*60}")
    print(f"[SUCCESS] Conversion complete!")
    print(f"Files processed: {files_processed}")
    print(f"Total icon conversions: {total_replacements}")
    print(f"{'='*60}")
    print("\nNote: Font Awesome is now the primary icon library.")
    print("Bootstrap Icons have been completely replaced.")

if __name__ == '__main__':
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    print("Converting Bootstrap Icons to Font Awesome...")
    print("="*60)
    main()
