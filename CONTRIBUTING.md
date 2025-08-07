# Contributing to PDF Chapter Splitter

Thank you for your interest in contributing to PDF Chapter Splitter! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Types of Contributions

We welcome various types of contributions:

- **Bug Reports**: Report bugs and issues
- **Feature Requests**: Suggest new features
- **Code Contributions**: Submit pull requests
- **Documentation**: Improve documentation
- **Testing**: Help test the application
- **Translation**: Help translate documentation

### Before You Start

1. **Check Existing Issues**: Look through existing issues to avoid duplicates
2. **Read Documentation**: Familiarize yourself with the project structure
3. **Set Up Development Environment**: Follow the installation guide

## 🛠️ Development Setup

### Prerequisites

- Python 3.8 or higher
- Git
- Tesseract OCR
- Virtual environment tool

### Local Development

1. **Fork the Repository**
   ```bash
   # Fork on GitHub, then clone your fork
   git clone https://github.com/[YOUR_USERNAME]/pdf-splitter.git
   cd pdf-splitter
   ```

2. **Set Up Environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # On macOS/Linux:
   source venv/bin/activate
   # On Windows:
   venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Install development dependencies
   pip install pytest black flake8 mypy
   ```

3. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

## 📝 Code Style

### Python Style Guide

We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) with some modifications:

- **Line Length**: 88 characters (Black default)
- **Docstrings**: Google style
- **Type Hints**: Use type hints where appropriate
- **Imports**: Group imports (standard library, third-party, local)

### Code Formatting

We use [Black](https://black.readthedocs.io/) for code formatting:

```bash
# Format code
black .

# Check formatting
black --check .
```

### Linting

We use [flake8](https://flake8.pycqa.org/) for linting:

```bash
# Run linter
flake8 .

# Configuration in setup.cfg or pyproject.toml
```

### Type Checking

We use [mypy](http://mypy-lang.org/) for type checking:

```bash
# Run type checker
mypy .
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_main.py

# Run with verbose output
pytest -v
```

### Writing Tests

- Write tests for new features
- Ensure tests cover edge cases
- Use descriptive test names
- Follow the existing test structure

### Test Structure

```
tests/
├── __init__.py
├── test_main.py
├── test_ocr.py
├── test_chapter_detection.py
└── fixtures/
    └── sample.pdf
```

## 📋 Pull Request Process

### Before Submitting

1. **Test Your Changes**
   ```bash
   # Run tests
   pytest
   
   # Check formatting
   black --check .
   
   # Run linter
   flake8 .
   
   # Type checking
   mypy .
   ```

2. **Update Documentation**
   - Update README.md if needed
   - Add docstrings for new functions
   - Update CHANGELOG.md

3. **Commit Guidelines**
   - Use conventional commit messages
   - Keep commits focused and atomic
   - Reference issues in commit messages

### Commit Message Format

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Maintenance tasks

**Examples:**
```
feat(ocr): add support for multiple OCR engines
fix(chapter-detection): handle edge case in page number parsing
docs(readme): add troubleshooting section
```

### Pull Request Template

When creating a PR, use this template:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Test addition
- [ ] Other (please describe)

## Testing
- [ ] Tests pass locally
- [ ] Added tests for new functionality
- [ ] Updated existing tests

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No breaking changes (or documented)

## Related Issues
Closes #(issue number)
```

## 🐛 Bug Reports

### Before Reporting

1. Check existing issues
2. Test with latest version
3. Reproduce the issue

### Bug Report Template

```markdown
**Describe the bug**
Clear description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Run command '...'
2. Use PDF '...'
3. See error

**Expected behavior**
What you expected to happen.

**Actual behavior**
What actually happened.

**Environment:**
- OS: [e.g. macOS 12.0]
- Python version: [e.g. 3.9.7]
- PDF Chapter Splitter version: [e.g. 1.0.0]
- Tesseract version: [e.g. 5.0.0]

**Additional context**
Add any other context about the problem.
```

## 💡 Feature Requests

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
Description of the problem.

**Describe the solution you'd like**
Clear description of what you want to happen.

**Describe alternatives you've considered**
Alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots.
```

## 📚 Documentation

### Contributing to Documentation

- Keep documentation up to date
- Add examples where helpful
- Use clear, concise language
- Include code examples
- Update installation instructions

### Documentation Structure

```
docs/
├── installation.md
├── usage.md
├── troubleshooting.md
├── api.md
└── examples/
    ├── basic_usage.md
    └── advanced_usage.md
```

## 🔧 Development Guidelines

### Code Quality

- Write clean, readable code
- Add comments for complex logic
- Use meaningful variable names
- Handle errors gracefully
- Follow DRY principles

### Performance

- Profile code for bottlenecks
- Optimize critical paths
- Consider memory usage
- Test with large PDFs

### Security

- Validate input data
- Handle file paths safely
- Avoid command injection
- Follow security best practices

## 🏷️ Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):

- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version number updated
- [ ] Release notes written
- [ ] Tag created

## 📞 Getting Help

- **Issues**: [GitHub Issues](https://github.com/[YOUR_USERNAME]/pdf-splitter/issues)
- **Discussions**: [GitHub Discussions](https://github.com/[YOUR_USERNAME]/pdf-splitter/discussions)
- **Email**: [YOUR_EMAIL]

## 🙏 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for contributing to PDF Chapter Splitter! 🚀 