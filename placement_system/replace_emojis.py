"""
Script to replace emojis with Bootstrap Icons in templates
Run this script to automatically replace common emojis with Bootstrap Icons
"""
import os
import re
from pathlib import Path

# Emoji to Bootstrap Icon mapping
EMOJI_TO_ICON = {
    '🎓': '<i class="bi bi-mortarboard-fill"></i>',
    '📊': '<i class="bi bi-bar-chart-fill"></i>',
    '💼': '<i class="bi bi-briefcase-fill"></i>',
    '📄': '<i class="bi bi-file-text"></i>',
    '👤': '<i class="bi bi-person-fill"></i>',
    '👥': '<i class="bi bi-people-fill"></i>',
    '🏢': '<i class="bi bi-building"></i>',
    '📈': '<i class="bi bi-graph-up-arrow"></i>',
    '📧': '<i class="bi bi-envelope-fill"></i>',
    '🚪': '<i class="bi bi-box-arrow-right"></i>',
    '🔐': '<i class="bi bi-lock-fill"></i>',
    '👨‍🎓': '<i class="bi bi-mortarboard"></i>',
    '➕': '<i class="bi bi-plus-circle-fill"></i>',
    '📅': '<i class="bi bi-calendar-event"></i>',
    '🔍': '<i class="bi bi-search"></i>',
    '📝': '<i class="bi bi-pencil-fill"></i>',
    '🎯': '<i class="bi bi-bullseye"></i>',
    '📞': '<i class="bi bi-telephone-fill"></i>',
    '✅': '<i class="bi bi-check-circle-fill"></i>',
    '📋': '<i class="bi bi-clipboard-check"></i>',
    '📍': '<i class="bi bi-geo-alt-fill"></i>',
    '📥': '<i class="bi bi-download"></i>',
    '📤': '<i class="bi bi-upload"></i>',
    '🧠': '<i class="bi bi-lightbulb-fill"></i>',
    '⚡': '<i class="bi bi-lightning-charge-fill"></i>',
    '🤖': '<i class="bi bi-robot"></i>',
    '🧭': '<i class="bi bi-compass"></i>',
    '📄': '<i class="bi bi-file-earmark-text"></i>',
    '🔒': '<i class="bi bi-shield-lock-fill"></i>',
    '🚀': '<i class="bi bi-rocket-takeoff-fill"></i>',
    '📌': '<i class="bi bi-pin-map-fill"></i>',
    '📭': '<i class="bi bi-inbox"></i>',
    '✓': '<i class="bi bi-check"></i>',
    '⚠': '<i class="bi bi-exclamation-triangle"></i>',
    '✕': '<i class="bi bi-x"></i>',
    'ℹ': '<i class="bi bi-info-circle"></i>',
    '👋': '<i class="bi bi-hand-thumbs-up"></i>',
}

def replace_emojis_in_file(file_path):
    """Replace emojis with Bootstrap Icons in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        replacements = 0
        
        for emoji, icon_html in EMOJI_TO_ICON.items():
            if emoji in content:
                # Replace emoji with icon
                content = content.replace(emoji, icon_html)
                count = original_content.count(emoji)
                replacements += count
        
        if replacements > 0:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[OK] {file_path}: Replaced {replacements} emojis")
            return replacements
        else:
            print(f"[SKIP] {file_path}: No emojis found")
            return 0
    except Exception as e:
        print(f"[ERROR] Error processing {file_path}: {e}")
        return 0

def main():
    """Main function to process all template files"""
    templates_dir = Path('templates')
    
    if not templates_dir.exists():
        print("❌ Templates directory not found!")
        return
    
    total_replacements = 0
    files_processed = 0
    
    # Process all HTML files in templates directory
    for html_file in templates_dir.rglob('*.html'):
        replacements = replace_emojis_in_file(html_file)
        total_replacements += replacements
        if replacements > 0:
            files_processed += 1
    
    print(f"\n{'='*60}")
    print(f"[SUCCESS] Processing complete!")
    print(f"Files processed: {files_processed}")
    print(f"Total replacements: {total_replacements}")
    print(f"{'='*60}")

if __name__ == '__main__':
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    print("Starting emoji replacement...")
    print("="*60)
    main()
