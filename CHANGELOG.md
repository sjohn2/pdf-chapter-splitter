# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project setup
- Core PDF chapter splitting functionality
- OCR integration for scanned PDFs
- Footer page number verification
- Multi-format chapter detection
- Zip archive creation
- Comprehensive documentation

### Changed
- Improved chapter detection algorithm
- Enhanced OCR accuracy with better configuration
- Refined page index mapping logic

### Fixed
- Fixed chapter detection for chapters 10-21
- Resolved page number extraction issues
- Corrected chapter boundary calculations

## [1.0.0] - 2024-08-07

### Added
- **Core Features**
  - PDF chapter splitting based on table of contents
  - OCR support for scanned PDFs using Tesseract
  - Footer page number verification for accuracy
  - Multi-format chapter detection (single line, multi-line)
  - Automatic zip archive creation
  - Chapter numbering in filenames

- **Technical Features**
  - PyMuPDF integration for PDF processing
  - Pytesseract integration for OCR
  - Pillow for image processing
  - Robust error handling
  - Command-line interface

- **Documentation**
  - Comprehensive README with installation and usage instructions
  - Contributing guidelines
  - MIT License
  - Troubleshooting guide
  - Code style guidelines

### Technical Details
- **Supported Formats**: PDF with text or scanned images
- **Chapter Detection**: Automatic from table of contents (page 4 by default)
- **Accuracy**: Footer-verified page extraction
- **Output**: Individual chapter PDFs + zip archive
- **Dependencies**: PyMuPDF, pytesseract, Pillow

### Performance
- Efficient page index mapping using footer verification
- Optimized OCR configuration for better accuracy
- Memory-efficient PDF processing

### Compatibility
- Python 3.8+
- Cross-platform (macOS, Linux, Windows)
- Tesseract OCR engine required

## [0.1.0] - 2024-08-07

### Added
- Initial development version
- Basic PDF processing functionality
- OCR text extraction
- Chapter detection from contents section
- PDF splitting capabilities

### Known Issues
- Limited chapter detection (only found 9 out of 21 chapters)
- Page number extraction accuracy issues
- No footer verification
- Basic error handling

---

## Version History Summary

### v1.0.0 (Current)
- **Major Release**: First stable version
- **Complete Feature Set**: All core functionality implemented
- **Production Ready**: Comprehensive testing and documentation
- **Open Source**: MIT license and contribution guidelines

### v0.1.0 (Development)
- **Initial Version**: Basic functionality
- **Proof of Concept**: Core algorithms developed
- **Learning Phase**: Iterative improvements and bug fixes

---

## Future Roadmap

### Planned Features (v1.1.0)
- [ ] GUI interface
- [ ] Batch processing for multiple PDFs
- [ ] Custom chapter detection patterns
- [ ] Progress indicators for large PDFs
- [ ] Export to different formats (EPUB, MOBI)

### Planned Features (v1.2.0)
- [ ] Web interface
- [ ] API endpoints
- [ ] Cloud processing support
- [ ] Advanced OCR options
- [ ] Chapter metadata extraction

### Planned Features (v2.0.0)
- [ ] Machine learning for chapter detection
- [ ] Multi-language support
- [ ] Plugin system
- [ ] Advanced formatting options
- [ ] Integration with document management systems

---

## Migration Guide

### From v0.1.0 to v1.0.0
- **Breaking Changes**: None
- **New Features**: Footer verification, improved chapter detection
- **Performance**: Significant improvements in accuracy and speed
- **Installation**: Updated dependencies and requirements

---

## Contributors

### v1.0.0
- Initial development and testing
- Documentation and project setup
- Bug fixes and improvements

---

## Acknowledgments

- [PyMuPDF](https://pymupdf.readthedocs.io/) for PDF processing
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) for text extraction
- [Pillow](https://python-pillow.org/) for image processing
- Open source community for inspiration and feedback 