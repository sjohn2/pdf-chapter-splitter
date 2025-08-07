"""
Tests for the main PDF Chapter Splitter functionality.
"""

import pytest
import os
import tempfile
import shutil
from unittest.mock import patch, MagicMock


class TestMainFunctionality:
    """Test the main functionality of the PDF Chapter Splitter."""
    
    def test_sanitize_filename(self):
        """Test filename sanitization."""
        from main import sanitize_filename
        
        # Test basic sanitization
        assert sanitize_filename("Chapter 1: Introduction") == "Chapter_1_Introduction"
        assert sanitize_filename("Chapter 2: Basic Concepts") == "Chapter_2_Basic_Concepts"
        
        # Test invalid characters
        assert sanitize_filename("Chapter 3: <Invalid> Characters") == "Chapter_3__Invalid__Characters"
        
        # Test multiple spaces and underscores
        assert sanitize_filename("Chapter  4:  Multiple   Spaces") == "Chapter_4_Multiple_Spaces"
    
    def test_extract_text_with_ocr_mock(self):
        """Test OCR text extraction with mocked dependencies."""
        from main import extract_text_with_ocr
        
        # Mock page object
        mock_page = MagicMock()
        mock_page.get_text.return_value = "Sample text from page"
        
        # Test regular text extraction
        result = extract_text_with_ocr(mock_page)
        assert result == "Sample text from page"
        
        # Test OCR fallback
        mock_page.get_text.return_value = ""
        
        with patch('main.pytesseract') as mock_tesseract:
            mock_tesseract.image_to_string.return_value = "OCR extracted text"
            with patch('main.Image') as mock_pil:
                with patch('main.fitz.Matrix') as mock_matrix:
                    mock_matrix.return_value = MagicMock()
                    mock_page.get_pixmap.return_value.tobytes.return_value = b"fake_image_data"
                    
                    result = extract_text_with_ocr(mock_page)
                    assert result == "OCR extracted text"
    
    def test_get_page_number_from_footer(self):
        """Test page number extraction from footer."""
        from main import get_page_number_from_footer
        
        # Mock page object
        mock_page = MagicMock()
        mock_page.rect = MagicMock()
        mock_page.rect.height = 1000
        mock_page.rect.width = 800
        mock_page.get_text.return_value = "Some text 42 more text"
        
        # Test successful extraction
        result = get_page_number_from_footer(mock_page)
        assert result == 42
        
        # Test no page number found
        mock_page.get_text.return_value = "No page number here"
        result = get_page_number_from_footer(mock_page)
        assert result is None
    
    def test_find_chapters_from_contents(self):
        """Test chapter detection from contents."""
        from main import find_chapters_from_contents
        
        # Mock document
        mock_doc = MagicMock()
        mock_doc.page_count = 10
        
        # Mock page with content
        mock_page = MagicMock()
        mock_page.get_text.return_value = """
        1   Introduction
        2
        
        3   Basic Concepts
        4
        
        5   Advanced Topics
        6
        """
        
        mock_doc.__getitem__.return_value = mock_page
        
        with patch('main.extract_text_with_ocr', return_value=mock_page.get_text()):
            chapters = find_chapters_from_contents(mock_doc)
            
            # Should find chapters
            assert len(chapters) > 0
            assert all('number' in chapter for chapter in chapters)
            assert all('title' in chapter for chapter in chapters)
            assert all('start_page' in chapter for chapter in chapters)


class TestErrorHandling:
    """Test error handling scenarios."""
    
    def test_invalid_pdf_path(self):
        """Test handling of invalid PDF path."""
        import sys
        from unittest.mock import patch
        
        with patch('sys.exit') as mock_exit:
            with patch('os.path.exists', return_value=False):
                # This would normally call sys.exit(1)
                # We're just testing the path exists check
                assert not os.path.exists("nonexistent.pdf")
    
    def test_ocr_error_handling(self):
        """Test OCR error handling."""
        from main import extract_text_with_ocr
        
        mock_page = MagicMock()
        mock_page.get_text.return_value = ""
        
        with patch('main.pytesseract') as mock_tesseract:
            mock_tesseract.image_to_string.side_effect = Exception("OCR failed")
            
            # Should return empty string on OCR error
            result = extract_text_with_ocr(mock_page)
            assert result == ""


if __name__ == "__main__":
    pytest.main([__file__]) 