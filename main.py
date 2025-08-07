#!/usr/bin/env python3
"""
PDF Chapter Splitter - Splits PDFs into chapters based on table of contents
"""

import argparse
import os
import re
import sys
import zipfile
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io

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

def find_chapters_from_contents(doc, content_pages=[3]):
    """
    Find chapters and their page numbers from the Contents section.
    
    Args:
        doc: PyMuPDF document
        content_pages: List of page indices to scan for contents (0-based)
        
    Returns:
        list: List of dictionaries with 'number', 'title', 'start_page'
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
    
    print("Analyzing content lines:")
    for i, line in enumerate(lines):
        line = line.strip()
        if not line or len(line) < 1:
            continue
        
        # Look for chapter patterns
        # Pattern 1: "10   Diseases and immunity" (chapter number, spaces, title)
        match1 = re.match(r'^(\d+)\s+([A-Za-z\s]+?)$', line)
        if match1:
            chapter_num = int(match1.group(1))
            title = match1.group(2).strip()
            
            # Look for page number on next line
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if re.match(r'^\d+$', next_line):
                    start_page = int(next_line)
                    
                    # Filter out sub-sections and exercise numbers
                    if (len(title) > 3 and 
                        not any(keyword in title.lower() for keyword in 
                               ['draw lines', 'distinguish', 'explain', 'name', 'identify', 'diagram', 'key', 'amphibians', 'birds', 'mammals', 'fish'])):
                        chapters.append({
                            'number': chapter_num,
                            'title': title,
                            'start_page': start_page
                        })
                        print(f"  Found Chapter {chapter_num}: {title} (page {start_page})")
                        continue
        
        # Pattern 2: "1" (chapter number on one line)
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
                    print(f"  Found Chapter {chapter_num}: {title} (page {start_page})")
    
    # Sort by chapter number
    chapters = sorted(chapters, key=lambda x: x['number'])
    
    print(f"\nFound {len(chapters)} chapters:")
    for chapter in chapters:
        print(f"  Chapter {chapter['number']}: {chapter['title']} (starts on page {chapter['start_page']})")
    
    return chapters

def create_chapter_boundaries_with_footer_verification(doc, chapters_with_pages):
    """
    Create chapter boundaries using footer page numbers to find correct page indices.
    
    Args:
        doc: PyMuPDF document
        chapters_with_pages: List of chapter dictionaries with 'number', 'title', 'start_page'
        
    Returns:
        list: List of chapter dictionaries with 'title', 'number', 'start', 'end', and 'page_indices'
    """
    chapters_with_boundaries = []
    
    for i, chapter in enumerate(chapters_with_pages):
        start_page_number = chapter['start_page']
        
        # Find the end page number (start of next chapter - 1, or end of document)
        end_page_number = 97  # Default to end of document
        for next_chapter in chapters_with_pages:
            if next_chapter['number'] == chapter['number'] + 1:
                end_page_number = next_chapter['start_page'] - 1
                break
        
        print(f"\nChapter {chapter['number']}: {chapter['title']}")
        print(f"Should contain pages {start_page_number} to {end_page_number}")
        
        # Find the actual page indices that correspond to these page numbers
        target_pages = list(range(start_page_number, end_page_number + 1))
        page_indices = find_page_indices_by_number(doc, target_pages)
        
        if not page_indices:
            print(f"Warning: Could not find correct page indices for Chapter {chapter['number']}")
            continue
        
        print(f"Found page indices: {page_indices}")
        
        # Verify page numbers from footers
        print(f"Verifying page numbers:")
        for idx in page_indices:
            page_number = get_page_number_from_footer(doc[idx])
            print(f"  Index {idx} -> Footer shows page {page_number}")
        
        chapters_with_boundaries.append({
            'title': chapter['title'],
            'number': chapter['number'],
            'start': min(page_indices),
            'end': max(page_indices),
            'page_indices': page_indices
        })
    
    return chapters_with_boundaries

def sanitize_filename(filename):
    """
    Sanitize a filename by removing or replacing invalid characters.
    """
    # Replace invalid characters with underscores
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    
    # Remove multiple consecutive underscores
    filename = re.sub(r'_+', '_', filename)
    
    # Remove leading/trailing underscores
    filename = filename.strip('_')
    
    return filename

def split_pdf_with_correct_indices(pdf_path, chapter_ranges):
    """
    Split a PDF into separate files based on chapter ranges using correct page indices.

    Args:
        pdf_path (str): The path to the input PDF file.
        chapter_ranges (list): A list of dictionaries, each containing 'title', 'number', 'start', 'end', and 'page_indices'.

    Returns:
        str: The path to the output directory containing the split PDFs.
    """
    try:
        doc = fitz.open(pdf_path)
        print(f"PDF opened successfully: {pdf_path}")
    except Exception as e:
        print(f"Error opening PDF: {e}")
        return None

    # Create output directory
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    output_dir = f"{base_name}_chapters"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")

    print(f"Splitting PDF into {len(chapter_ranges)} chapters...")
    
    created_files = []
    
    for i, chapter in enumerate(chapter_ranges):
        page_indices = chapter.get('page_indices', [])
        
        if not page_indices:
            print(f"Skipping Chapter {chapter['number']} - no page indices found")
            continue
        
        # Create filename with chapter number
        chapter_num = chapter.get('number', i + 1)
        safe_title = sanitize_filename(chapter['title'])
        output_filename = f"Chapter_{chapter_num:02d}_{safe_title}.pdf"
        output_path = os.path.join(output_dir, output_filename)
        
        try:
            # Create a new PDF with the correct page indices
            new_doc = fitz.open()
            
            # Add pages in the correct order using page_indices
            for idx in page_indices:
                new_doc.insert_pdf(doc, from_page=idx, to_page=idx)
            
            new_doc.save(output_path)
            new_doc.close()
            
            print(f"Created: {output_filename} ({len(page_indices)} pages)")
            created_files.append(output_path)
            
        except Exception as e:
            print(f"Error creating {output_filename}: {e}")
            continue

    doc.close()
    
    # Create a zip archive
    zip_filename = f"{base_name}_chapters.zip"
    try:
        with zipfile.ZipFile(zip_filename, 'w') as zipf:
            for file_path in created_files:
                zipf.write(file_path, os.path.basename(file_path))
        print(f"Creating zip archive at: {zip_filename}")
    except Exception as e:
        print(f"Error creating zip archive: {e}")

    return output_dir

def main():
    parser = argparse.ArgumentParser(description='Split a PDF into chapters based on table of contents')
    parser.add_argument('pdf_path', help='Path to the input PDF file')
    args = parser.parse_args()
    
    pdf_path = args.pdf_path
    
    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        sys.exit(1)
    
    try:
        # Open PDF and find chapters
        doc = fitz.open(pdf_path)
        print(f"Analyzing PDF: {pdf_path}")
        print(f"Total pages: {doc.page_count}")
        
        # Find chapters from contents section
        chapters_with_pages = find_chapters_from_contents(doc)
        
        if not chapters_with_pages:
            print("No chapters found in Contents section. Exiting.")
            return
        
        # Create chapter boundaries with footer verification
        chapter_ranges = create_chapter_boundaries_with_footer_verification(doc, chapters_with_pages)
        
        print(f"\nChapter ranges:")
        for i, chapter in enumerate(chapter_ranges):
            print(f"  {i+1}. {chapter['title']} (Pages {chapter['start']+1}-{chapter['end']+1}, {len(chapter['page_indices'])} pages)")
        
        # Split the PDF
        output_dir = split_pdf_with_correct_indices(pdf_path, chapter_ranges)
        
        print(f"\nSuccess! Your chapters are in the '{output_dir}' folder.")
        
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()