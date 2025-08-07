#!/usr/bin/env python3
"""
Analyze Contents Pages - Find the full extent of the Contents section
"""

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import re

def extract_text_with_ocr(page):
    """
    Extract text from a page using OCR if regular text extraction fails.
    """
    # First try regular text extraction
    text = page.get_text("text")
    if text.strip():
        return text
    
    # If no text found, try OCR
    try:
        # Convert page to image with higher resolution for better OCR
        pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))
        img_data = pix.tobytes("png")
        img = Image.open(io.BytesIO(img_data))
        
        # Extract text using OCR with better configuration
        text = pytesseract.image_to_string(img, config='--psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz .,:;()-')
        return text
    except Exception as e:
        print(f"OCR error: {e}")
        return ""

def analyze_contents_section(pdf_path):
    """
    Analyze the PDF to find the full Contents section and count chapters.
    """
    print(f"Analyzing PDF: {pdf_path}")
    
    try:
        doc = fitz.open(pdf_path)
        print(f"Total pages: {doc.page_count}")
    except Exception as e:
        print(f"Error opening PDF: {e}")
        return
    
    # Look for pages that contain "Contents" or chapter-like content
    contents_pages = []
    chapter_count = 0
    
    print("\nScanning all pages for Contents section...")
    
    for i in range(doc.page_count):
        text = extract_text_with_ocr(doc[i])
        
        # Check if this page contains "Contents" or chapter-like content
        if "contents" in text.lower() or "chapter" in text.lower():
            print(f"\nPage {i+1} (index {i}):")
            print("=" * 50)
            print(text[:500] + "..." if len(text) > 500 else text)
            print("=" * 50)
            contents_pages.append(i)
            
            # Count potential chapters on this page
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                # Look for lines that start with numbers (potential chapter numbers)
                if re.match(r'^\d+', line):
                    print(f"  Potential chapter line: '{line}'")
                    chapter_count += 1
    
    print(f"\nFound Contents section on pages: {[p+1 for p in contents_pages]}")
    print(f"Total potential chapters found: {chapter_count}")
    
    # Now let's look more carefully at the first few pages to understand the pattern
    print(f"\nDetailed analysis of first 10 pages:")
    for i in range(min(10, doc.page_count)):
        text = extract_text_with_ocr(doc[i])
        if "contents" in text.lower() or "chapter" in text.lower():
            print(f"\nPage {i+1} (index {i}):")
            print("-" * 30)
            lines = text.split('\n')
            for j, line in enumerate(lines):
                line = line.strip()
                if re.match(r'^\d+', line) and len(line) > 2:
                    print(f"  Line {j}: '{line}'")
    
    doc.close()

def main():
    pdf_path = "Cambridge IGCSE™️ Biology Workbook 3rd Edition (Dave Hayward) (z-lib.org) (1).pdf"
    analyze_contents_section(pdf_path)

if __name__ == "__main__":
    main() 