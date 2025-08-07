import fitz
import pytesseract
from PIL import Image
import io
import re

def analyze_pdf_structure():
    doc = fitz.open('Cambridge IGCSE™️ Biology Workbook 3rd Edition (Dave Hayward) (z-lib.org) (1).pdf')
    print(f'Total pages: {doc.page_count}')
    
    # Analyze the Contents section (pages 4-6)
    print("\n=== ANALYZING CONTENTS SECTION ===")
    for i in range(3, 6):  # Pages 4-6 (0-based indexing)
        page = doc[i]
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        img_data = pix.tobytes('png')
        img = Image.open(io.BytesIO(img_data))
        text = pytesseract.image_to_string(img, config='--psm 6')
        
        print(f'\nPage {i+1}:')
        print(text)
        print('---')
        
        # Try to find chapter patterns
        lines = text.split('\n')
        for j, line in enumerate(lines):
            line = line.strip()
            if re.match(r'^\d+\s+[A-Za-z]', line):
                print(f"Potential chapter line {j}: '{line}'")
                # Check if next line is a number
                if j + 1 < len(lines):
                    next_line = lines[j + 1].strip()
                    if re.match(r'^\d+$', next_line):
                        print(f"  Next line is number: '{next_line}'")

if __name__ == "__main__":
    analyze_pdf_structure() 