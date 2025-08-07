#!/usr/bin/env python3
"""
Test Chapter 1 Extraction - Creates only Chapter 1 PDF to verify accuracy
"""

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import re
import os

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

def find_chapters_from_contents(doc, content_pages=[3, 4, 5]):
    """
    Find chapters and their page numbers from the Contents section.
    """
    print("Extracting chapter information from Contents section...")
    
    # Extract text from content pages
    full_content_text = ""
    for page_num in content_pages:
        if page_num < doc.page_count:
            print(f"Processing page {page_num + 1} for contents...")
            text = extract_text_with_ocr(doc[page_num])
            full_content_text += text + "\n"
    
    # Parse chapters from the content text
    chapters = []
    lines = full_content_text.split('\n')
    
    # Pattern to match chapter entries with page numbers
    patterns = [
        r'^(\d+)\s+([A-Za-z\s]+?)\s+(\d+)$',  # 1 Functions 1
        r'^(\d+)\.\s+([A-Za-z\s]+?)\s+(\d+)$',  # 1. Functions 1
        r'^Chapter\s+(\d+)\s+([A-Za-z\s]+?)\s+(\d+)$',  # Chapter 1 Functions 1
        r'^(\d+)\s+([A-Za-z\s]+?)\s+(\d+)\s*$',  # 1 Functions 1 (with trailing spaces)
    ]
    
    # First pass: try to match patterns where page number is on same line
    for i, line in enumerate(lines):
        line = line.strip()
        if not line or len(line) < 3:
            continue
        
        # Try to match chapter patterns
        for pattern in patterns:
            match = re.match(pattern, line, re.IGNORECASE)
            if match:
                chapter_num = int(match.group(1))
                title = match.group(2).strip()
                start_page = int(match.group(3))
                
                # Filter out sub-sections
                if (len(title) > 3 and 
                    not any(keyword in title.lower() for keyword in 
                           ['mapping', 'definition', 'example', 'exercise', 'summary', 'composite', 'modulus', 'inverse'])):
                    chapters.append({
                        'number': chapter_num,
                        'title': title,
                        'start_page': start_page
                    })
                    break
        
        # If no pattern matched, check if it looks like a chapter title
        if re.match(r'^\d+\s+[A-Za-z]', line):
            pass  # Potential chapter line
    
    # Second pass: look for chapter titles with page numbers on next line
    for i, line in enumerate(lines):
        line = line.strip()
        if not line or len(line) < 3:
            continue
        
        # Check if this line looks like a chapter title (starts with number + space + text)
        chapter_match = re.match(r'^(\d+)\s+(.+)$', line)
        if chapter_match:
            chapter_num = int(chapter_match.group(1))
            title = chapter_match.group(2).strip()
            
            # Check if next line is just a number (page number)
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if re.match(r'^\d+$', next_line):
                    start_page = int(next_line)
                    chapters.append({
                        'number': chapter_num,
                        'title': title,
                        'start_page': start_page
                    })
    
    # Third pass: look for format where chapter number, title, and page number are all on separate lines
    for i, line in enumerate(lines):
        line = line.strip()
        if not line or len(line) < 1:
            continue
        
        # Check if this line is just a number (could be chapter number)
        if re.match(r'^\d+$', line) and i + 2 < len(lines):
            chapter_num = int(line)
            next_line = lines[i + 1].strip()
            next_next_line = lines[i + 2].strip()
            
            # Check if next line looks like a title and next-next line is a page number
            if (len(next_line) > 3 and 
                re.match(r'^[A-Za-z]', next_line) and 
                re.match(r'^\d+$', next_next_line)):
                
                title = next_line
                start_page = int(next_next_line)
                
                # Filter out sub-sections and exercise numbers
                if (len(title) > 3 and 
                    not any(keyword in title.lower() for keyword in 
                           ['draw lines', 'distinguish', 'explain', 'name', 'identify', 'diagram', 'key', 'amphibians', 'birds', 'mammals', 'fish'])):
                    chapters.append({
                        'number': chapter_num,
                        'title': title,
                        'start_page': start_page
                    })
    
    # Remove duplicates based on chapter number, keeping the one with the correct page number
    seen_numbers = set()
    unique_chapters = []
    
    # Sort chapters by page number to prioritize earlier pages
    chapters = sorted(chapters, key=lambda x: x['start_page'])
    
    for chapter in chapters:
        if chapter['number'] not in seen_numbers:
            unique_chapters.append(chapter)
            seen_numbers.add(chapter['number'])
        else:
            # If we already have this chapter number, replace it if this one has a better page number
            existing = next(c for c in unique_chapters if c['number'] == chapter['number'])
            if chapter['start_page'] < existing['start_page']:
                # Replace with the earlier page number
                unique_chapters.remove(existing)
                unique_chapters.append(chapter)
    
    # Sort by chapter number
    unique_chapters = sorted(unique_chapters, key=lambda x: x['number'])
    
    print(f"Found {len(unique_chapters)} chapters:")
    for chapter in unique_chapters:
        print(f"  Chapter {chapter['number']}: {chapter['title']} (starts on page {chapter['start_page']})")
    
    return unique_chapters

def create_chapter1_pdf(pdf_path):
    """
    Create only Chapter 1 PDF to test accuracy.
    """
    print(f"Testing Chapter 1 extraction for: {pdf_path}")
    
    try:
        doc = fitz.open(pdf_path)
        print(f"PDF opened successfully. Total pages: {doc.page_count}")
    except Exception as e:
        print(f"Error opening PDF: {e}")
        return None
    
    # Find chapters from contents section
    chapters_with_pages = find_chapters_from_contents(doc)
    
    if not chapters_with_pages:
        print("No chapters found in Contents section.")
        return None
    
    # Find Chapter 1
    chapter1 = None
    for chapter in chapters_with_pages:
        if chapter['number'] == 1:
            chapter1 = chapter
            break
    
    if not chapter1:
        print("Chapter 1 not found!")
        return None
    
    print(f"\nFound Chapter 1: {chapter1['title']} (starts on page {chapter1['start_page']})")
    
    # Calculate Chapter 1 boundaries
    start_page = chapter1['start_page'] - 1  # Convert to 0-based indexing
    
    # Find the end page (start of next chapter - 1, or end of document)
    end_page = doc.page_count - 1
    for chapter in chapters_with_pages:
        if chapter['number'] == 2:
            end_page = chapter['start_page'] - 2  # -2 because next chapter starts on that page
            break
    
    print(f"Chapter 1 boundaries: Pages {start_page + 1} to {end_page + 1}")
    
    # Create Chapter 1 PDF
    try:
        new_doc = fitz.open()
        new_doc.insert_pdf(doc, from_page=start_page, to_page=end_page)
        
        # Create output filename
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        safe_title = chapter1['title'].replace(' ', '_').replace('/', '_').replace('\\', '_')
        output_filename = f"TEST_Chapter_01_{safe_title}.pdf"
        
        new_doc.save(output_filename)
        new_doc.close()
        
        print(f"Created: {output_filename}")
        print(f"Chapter 1 PDF contains {end_page - start_page + 1} pages")
        
        return output_filename
        
    except Exception as e:
        print(f"Error creating Chapter 1 PDF: {e}")
        return None

def main():
    # Test with Biology workbook
    pdf_path = "Cambridge IGCSE™️ Biology Workbook 3rd Edition (Dave Hayward) (z-lib.org) (1).pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        return
    
    print("=== TESTING BIOLOGY WORKBOOK ===")
    result = create_chapter1_pdf(pdf_path)
    
    if result:
        print(f"\nSuccess! Chapter 1 PDF created: {result}")
    else:
        print("\nFailed to create Chapter 1 PDF.")
    
    # Test with Mathematics workbook
    math_pdf_path = "Cambridge IGCSE®️ and O Level Additional Mathematics Practice Book (Muriel James).pdf"
    
    if os.path.exists(math_pdf_path):
        print("\n=== TESTING MATHEMATICS WORKBOOK ===")
        math_result = create_chapter1_pdf(math_pdf_path)
        
        if math_result:
            print(f"\nSuccess! Chapter 1 PDF created: {math_result}")
        else:
            print("\nFailed to create Chapter 1 PDF.")
    else:
        print(f"\nMathematics workbook not found: {math_pdf_path}")

if __name__ == "__main__":
    main() 