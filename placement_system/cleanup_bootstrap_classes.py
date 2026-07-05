"""
Clean up leftover Bootstrap Icon classes
Removes 'bi' class from elements that now use Font Awesome
"""
import re
from pathlib import Path

def clean_file(file_path):
    """Remove 'bi' class from elements"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        replacements = 0
        
        # Remove 'bi' class when it appears with Font Awesome classes
        # Pattern: class="bi fas fa-..." or class="bi fa-..."
        patterns = [
            (r'class="bi\s+([^"]*fa[^"]*)"', r'class="\1"'),
            (r"class='bi\s+([^']*fa[^']*)'", r"class='\1'"),
            (r'class="([^"]*fa[^"]*)\s+bi"', r'class="\1"'),
            (r"class='([^']*fa[^']*)\s+bi'", r"class='\1'"),
            (r'\s+bi\s+', ' '),  # Remove standalone 'bi' with spaces
            (r'\s+bi"', '"'),     # Remove 'bi' at end
            (r'\s+bi\'', "'"),    # Remove 'bi' at end (single quote)
        ]
        
        for pattern, replacement in patterns:
            matches = len(re.findall(pattern, content))
            if matches > 0:
                content = re.sub(pattern, replacement, content)
                replacements += matches
        
        if replacements > 0:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[OK] {file_path}: Cleaned {replacements} instances")
            return replacements
        return 0
    except Exception as e:
        print(f"[ERROR] {file_path}: {e}")
        return 0

def main():
    templates_dir = Path('templates')
    total = 0
    
    for html_file in templates_dir.rglob('*.html'):
        total += clean_file(html_file)
    
    print(f"\nTotal cleanup operations: {total}")

if __name__ == '__main__':
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    print("Cleaning up Bootstrap Icon classes...")
    main()
