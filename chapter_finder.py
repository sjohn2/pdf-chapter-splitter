#!/usr/bin/env python3
"""
Simple Chapter Finder - Identifies chapters and their page numbers from PDF Contents section
"""

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import re
import sys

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

def find_chapters_from_contents(pdf_path, content_pages=[3, 4, 5]):
    """
    Find chapters and their page numbers from the Contents section.
    
    Args:
        pdf_path: Path to the PDF file
        content_pages: List of page indices to scan for contents (0-based)
        
    Returns:
        list: List of dictionaries with 'number', 'title', 'start_page'
    """
    print(f"Analyzing PDF: {pdf_path}")
    
    try:
        doc = fitz.open(pdf_path)
        print(f"PDF opened successfully. Total pages: {doc.page_count}")
    except Exception as e:
        print(f"Error opening PDF: {e}")
        return []
    
    # Extract text from content pages
    full_content_text = ""
    for page_num in content_pages:
        if page_num < doc.page_count:
            print(f"Processing page {page_num + 1} for contents...")
            text = extract_text_with_ocr(doc[page_num])
            full_content_text += text + "\n"
    
    print(f"\n=== EXTRACTED CONTENT TEXT ===")
    print(full_content_text)
    print(f"=== END OF CONTENT TEXT ===\n")
    
    # Parse chapters from the content text
    chapters = []
    lines = full_content_text.split('\n')
    
    print("=== PARSING CHAPTERS ===")
    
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
        
        print(f"Line {i}: '{line}'")
        
        # Try to match chapter patterns
        for pattern in patterns:
            match = re.match(pattern, line, re.IGNORECASE)
            if match:
                chapter_num = int(match.group(1))
                title = match.group(2).strip()
                start_page = int(match.group(3))
                
                print(f"  -> MATCHED: Chapter {chapter_num} - '{title}' - page {start_page}")
                chapters.append({
                    'number': chapter_num,
                    'title': title,
                    'start_page': start_page
                })
                break
        
        # If no pattern matched, check if it looks like a chapter title
        if re.match(r'^\d+\s+[A-Za-z]', line):
            print(f"  -> Potential chapter line (no page number found)")
    
    # Second pass: look for chapter titles with page numbers on next line
    print("\n=== SECOND PASS: LOOKING FOR PAGE NUMBERS ON NEXT LINE ===")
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
                    print(f"Line {i}: '{line}' -> Chapter {chapter_num} - '{title}' - page {start_page}")
                    chapters.append({
                        'number': chapter_num,
                        'title': title,
                        'start_page': start_page
                    })
                else:
                    print(f"Line {i}: '{line}' -> Chapter {chapter_num} - '{title}' (no page number on next line)")
    
    # Third pass: look for format where chapter number, title, and page number are all on separate lines
    print("\n=== THIRD PASS: LOOKING FOR SEPARATE LINES FORMAT ===")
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
                    print(f"Line {i}: '{line}' -> Chapter {chapter_num} - '{title}' - page {start_page}")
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
                print(f"Replaced Chapter {chapter['number']} with earlier page number: {chapter['start_page']}")
    
    # Sort by chapter number
    unique_chapters = sorted(unique_chapters, key=lambda x: x['number'])
    
    print(f"\n=== FOUND CHAPTERS ===")
    for chapter in unique_chapters:
        print(f"Chapter {chapter['number']}: {chapter['title']} (starts on page {chapter['start_page']})")
    
    return unique_chapters

def main():
    if len(sys.argv) != 2:
        print("Usage: python chapter_finder.py <pdf_file>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    chapters = find_chapters_from_contents(pdf_path)
    
    print(f"\n=== SUMMARY ===")
    print(f"Found {len(chapters)} chapters")
    if chapters:
        print("Chapter ranges:")
        for i, chapter in enumerate(chapters):
            if i + 1 < len(chapters):
                end_page = chapters[i + 1]['start_page'] - 1
            else:
                end_page = "end of document"
            print(f"  Chapter {chapter['number']}: Pages {chapter['start_page']}-{end_page}")

if __name__ == "__main__":
    main() 