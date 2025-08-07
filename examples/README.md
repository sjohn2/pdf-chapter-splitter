# Examples

This directory contains examples and sample files for the PDF Chapter Splitter.

## Usage Examples

### Basic Usage
```bash
# Split a PDF into chapters
python main.py "path/to/your/textbook.pdf"
```

### Expected Output
After running the script, you'll get:
- A folder named `{pdf_name}_chapters/` containing individual chapter PDFs
- A zip file named `{pdf_name}_chapters.zip` containing all chapters

### Example Output Structure
```
your_textbook_chapters/
├── Chapter_01_Introduction.pdf
├── Chapter_02_Basic_Concepts.pdf
├── Chapter_03_Advanced_Topics.pdf
└── ...
your_textbook_chapters.zip
```

## Sample Files

Place your test PDF files here to experiment with the tool.

**Note**: Due to copyright considerations, we don't include sample PDF files in this repository. Please use your own PDF textbooks for testing.

## Testing

To test the tool with your own PDFs:

1. Place your PDF file in this directory
2. Run: `python main.py "your_file.pdf"`
3. Check the output in the generated `{filename}_chapters/` folder

## Troubleshooting

If you encounter issues:
- Ensure Tesseract OCR is installed
- Check that your PDF has a clear table of contents
- Verify the PDF is not password-protected
- Make sure the PDF has readable text or clear scanned images 