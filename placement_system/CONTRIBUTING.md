# Contributing to Placement Management System

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please be respectful and professional in all interactions.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)
   - Screenshots if applicable

### Suggesting Features

1. Open a new issue with the "enhancement" label
2. Describe the feature and its use case
3. Explain why it would be valuable

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow PEP 8 style guide
   - Add docstrings to functions
   - Write tests for new features
   - Update documentation

4. **Run tests**
   ```bash
   pytest
   black app/ tests/
   flake8 app/ tests/
   ```

5. **Commit your changes**
   ```bash
   git commit -m "feat: add new feature"
   ```
   
   Use conventional commits:
   - `feat:` new feature
   - `fix:` bug fix
   - `docs:` documentation
   - `test:` tests
   - `refactor:` code refactoring
   - `style:` formatting
   - `chore:` maintenance

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create Pull Request**
   - Provide clear description
   - Reference related issues
   - Ensure CI passes

## Development Setup

See [README.md](README.md) for installation instructions.

## Testing

- Write unit tests for new functions
- Write integration tests for new features
- Aim for >80% code coverage

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific tests
pytest tests/test_auth.py
```

## Code Style

- Follow PEP 8
- Use Black for formatting
- Maximum line length: 120 characters
- Use type hints where appropriate

```bash
# Format code
black app/ tests/

# Check style
flake8 app/ tests/ --max-line-length=120
```

## Documentation

- Update README.md if needed
- Add docstrings to new functions
- Update API documentation
- Add comments for complex logic

## Review Process

1. Maintainers will review your PR
2. Address any feedback
3. Once approved, PR will be merged

## Questions?

Feel free to open an issue for any questions!

Thank you for contributing! 🎉
