#!/usr/bin/env python3
"""
Test Chapter 1 Extraction with Footer Page Numbers - Verifies correct page extraction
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

def get_page_number_from_footer(page):
    """
    Extract page number from the footer of a page.
    """
    try:
        # Get the page dimensions
        rect = page.rect
        
        # Focus on the bottom area (footer) - last 10% of the page
        footer_rect = fitz.Rect(0, rect.height * 0.9, rect.width, rect.height)
        
        # Extract text from footer area
        footer_text = page.get_text("text", clip=footer_rect)
        
        # Look for page numbers in the footer text
        page_numbers = re.findall(r'\b(\d+)\b', footer_text)
        
        if page_numbers:
            # Return the first number found (usually the page number)
            return int(page_numbers[0])
        
        # If no text found, try OCR on the footer area
        pix = page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=footer_rect)
        img_data = pix.tobytes("png")
        img = Image.open(io.BytesIO(img_data))
        
        footer_text = pytesseract.image_to_string(img, config='--psm 6 -c tessedit_char_whitelist=0123456789')
        
        page_numbers = re.findall(r'\b(\d+)\b', footer_text)
        if page_numbers:
            return int(page_numbers[0])
        
        return None
        
    except Exception as e:
        print(f"Error extracting page number from footer: {e}")
        return None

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
    
    # Sort by chapter number
    chapters = sorted(chapters, key=lambda x: x['number'])
    
    print(f"Found {len(chapters)} chapters:")
    for chapter in chapters:
        print(f"  Chapter {chapter['number']}: {chapter['title']} (starts on page {chapter['start_page']})")
    
    return chapters

def verify_page_numbers(doc, start_page_idx, end_page_idx):
    """
    Verify that the extracted pages have the correct page numbers in their footers.
    """
    print(f"\nVerifying page numbers for pages {start_page_idx + 1} to {end_page_idx + 1}:")
    
    for i in range(start_page_idx, end_page_idx + 1):
        if i < doc.page_count:
            page_number = get_page_number_from_footer(doc[i])
            print(f"  Page {i + 1} (0-based) -> Footer shows page {page_number}")
    
    # Check the first and last pages of the range
    if start_page_idx < doc.page_count:
        first_page_number = get_page_number_from_footer(doc[start_page_idx])
        print(f"\nFirst page of range (index {start_page_idx}) -> Footer shows page {first_page_number}")
    
    if end_page_idx < doc.page_count:
        last_page_number = get_page_number_from_footer(doc[end_page_idx])
        print(f"Last page of range (index {end_page_idx}) -> Footer shows page {last_page_number}")

def find_page_indices_by_number(doc, target_page_numbers):
    """
    Find the page indices that correspond to specific page numbers by reading footers.
    
    Args:
        doc: PyMuPDF document
        target_page_numbers: List of page numbers to find (e.g., [2, 3, 4, 5, 6])
        
    Returns:
        list: List of page indices that correspond to the target page numbers
    """
    print(f"Scanning all pages to find indices for page numbers: {target_page_numbers}")
    
    page_indices = []
    found_pages = set()
    
    for i in range(doc.page_count):
        page_number = get_page_number_from_footer(doc[i])
        if page_number in target_page_numbers and page_number not in found_pages:
            page_indices.append(i)
            found_pages.add(page_number)
            print(f"  Found page {page_number} at index {i}")
    
    # Sort by page number to maintain order
    page_indices.sort(key=lambda idx: get_page_number_from_footer(doc[idx]))
    
    return page_indices

def create_chapter_pdf_with_verification(pdf_path, target_chapter_number):
    """
    Create a specific chapter PDF and verify page numbers from footers.
    """
    print(f"Testing Chapter {target_chapter_number} extraction for: {pdf_path}")
    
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
    
    # Find target chapter
    target_chapter = None
    for chapter in chapters_with_pages:
        if chapter['number'] == target_chapter_number:
            target_chapter = chapter
            break
    
    if not target_chapter:
        print(f"Chapter {target_chapter_number} not found!")
        return None
    
    print(f"\nFound Chapter {target_chapter_number}: {target_chapter['title']} (starts on page {target_chapter['start_page']})")
    
    # Calculate chapter boundaries
    start_page_number = target_chapter['start_page']
    
    # Find the end page number (start of next chapter - 1, or end of document)
    end_page_number = 97  # Default to end of document
    for chapter in chapters_with_pages:
        if chapter['number'] == target_chapter_number + 1:
            end_page_number = chapter['start_page'] - 1
            break
    
    print(f"Chapter {target_chapter_number} should contain pages {start_page_number} to {end_page_number}")
    
    # Find the actual page indices that correspond to these page numbers
    target_pages = list(range(start_page_number, end_page_number + 1))
    page_indices = find_page_indices_by_number(doc, target_pages)
    
    if not page_indices:
        print("Could not find the correct page indices!")
        return None
    
    print(f"Found page indices: {page_indices}")
    
    # Verify page numbers from footers
    print(f"\nVerifying page numbers for indices {page_indices}:")
    for idx in page_indices:
        page_number = get_page_number_from_footer(doc[idx])
        print(f"  Index {idx} -> Footer shows page {page_number}")
    
    # Create chapter PDF using the correct page indices
    try:
        new_doc = fitz.open()
        
        # Add pages in the correct order
        for idx in page_indices:
            new_doc.insert_pdf(doc, from_page=idx, to_page=idx)
        
        # Create output filename
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        safe_title = target_chapter['title'].replace(' ', '_').replace('/', '_').replace('\\', '_')
        output_filename = f"CORRECT_Chapter_{target_chapter_number:02d}_{safe_title}.pdf"
        
        new_doc.save(output_filename)
        new_doc.close()
        
        print(f"\nCreated: {output_filename}")
        print(f"Chapter {target_chapter_number} PDF contains {len(page_indices)} pages")
        
        return output_filename
        
    except Exception as e:
        print(f"Error creating Chapter {target_chapter_number} PDF: {e}")
        return None

def main():
    # Test with Biology workbook
    pdf_path = "Cambridge IGCSE™️ Biology Workbook 3rd Edition (Dave Hayward) (z-lib.org) (1).pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        return
    
    print("=== TESTING MULTIPLE CHAPTERS WITH FOOTER VERIFICATION ===")
    
    # Test Chapter 1
    print("\n" + "="*60)
    print("TESTING CHAPTER 1")
    print("="*60)
    result1 = create_chapter_pdf_with_verification(pdf_path, 1)
    
    # Test Chapter 2
    print("\n" + "="*60)
    print("TESTING CHAPTER 2")
    print("="*60)
    result2 = create_chapter_pdf_with_verification(pdf_path, 2)
    
    # Test Chapter 10 (if it exists)
    print("\n" + "="*60)
    print("TESTING CHAPTER 10")
    print("="*60)
    result10 = create_chapter_pdf_with_verification(pdf_path, 10)
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    if result1:
        print(f"✓ Chapter 1 PDF created: {result1}")
    else:
        print("✗ Failed to create Chapter 1 PDF")
        
    if result2:
        print(f"✓ Chapter 2 PDF created: {result2}")
    else:
        print("✗ Failed to create Chapter 2 PDF")
        
    if result10:
        print(f"✓ Chapter 10 PDF created: {result10}")
    else:
        print("✗ Failed to create Chapter 10 PDF (may not exist)")

if __name__ == "__main__":
    main() 