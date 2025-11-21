# Contributing to Colony Automation System

Thank you for your interest in contributing to this project! This document provides guidelines and information for contributors.

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- Virtual environment (recommended)

### Development Setup

1. **Fork the repository**
   ```bash
   # Fork the repository on GitHub, then clone your fork
   git clone https://github.com/your-username/colony-automation.git
   cd colony-automation
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

4. **Install the package in development mode**
   ```bash
   pip install -e .
   ```

5. **Set up configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your test configuration
   ```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Your Changes

- Follow the existing code style and conventions
- Add tests for new functionality
- Update documentation as needed

### 3. Run Tests

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html

# Run specific test file
python -m pytest tests/test_config.py
```

### 4. Code Quality Checks

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

### 5. Commit Your Changes

```bash
git add .
git commit -m "feat: add your feature description"
```

Use conventional commit messages:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `style:` for formatting changes
- `refactor:` for code refactoring
- `test:` for test changes
- `chore:` for maintenance tasks

### 6. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub with:
- Clear title and description
- Reference any related issues
- Include screenshots if applicable

## Code Style Guidelines

### Python Style

We follow PEP 8 with some additional guidelines:

```python
# Use type hints
def process_data(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Process input data and return results."""
    # Implementation here
    pass

# Use docstrings for all public functions and classes
class DataProcessor:
    """Processes data for colony automation."""
    
    def __init__(self, config: ConfigManager) -> None:
        """Initialize the data processor.
        
        Args:
            config: Configuration manager instance
        """
        self.config = config
```

### Import Organization

```python
# Standard library imports
import os
import sys
from typing import Dict, List, Optional

# Third-party imports
import yaml
from dotenv import load_dotenv

# Local imports
from src.config import ConfigManager
from src.scheduler import TaskScheduler
```

### Error Handling

```python
def risky_operation() -> bool:
    """Perform a risky operation with proper error handling."""
    try:
        # Operation that might fail
        result = perform_operation()
        return True
    except SpecificException as e:
        logger.error(f"Specific error occurred: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise
```

## Testing Guidelines

### Writing Tests

1. **Test Structure**
   ```python
   class TestFeature(unittest.TestCase):
       """Test the new feature."""
       
       def setUp(self):
           """Set up test environment."""
           self.config = TestConfig()
       
       def test_feature_success(self):
           """Test successful feature operation."""
           result = feature_function(self.config)
           self.assertTrue(result)
       
       def test_feature_failure(self):
           """Test feature failure handling."""
           with self.assertRaises(ValueError):
               feature_function(invalid_config)
   ```

2. **Mock External Dependencies**
   ```python
   from unittest.mock import Mock, patch
   
   def test_with_mock(self):
       """Test with mocked external service."""
       with patch('src.external.api_call') as mock_api:
           mock_api.return_value = {"status": "success"}
           result = function_using_api()
           self.assertTrue(result)
   ```

3. **Test Coverage**
   - Aim for >80% code coverage
   - Test both success and failure paths
   - Test edge cases and boundary conditions

### Running Tests

```bash
# Run all tests with coverage
pytest --cov=src --cov-report=term-missing

# Run specific test categories
pytest tests/test_config.py -v
pytest tests/ -k "test_config" -v

# Generate coverage report
pytest --cov=src --cov-report=html
# Open htmlcov/index.html to view the report
```

## Documentation

### Code Documentation

- Use docstrings for all public functions, classes, and methods
- Follow Google-style docstring format
- Include type hints for function parameters and return values

### README Updates

- Update README.md for significant feature changes
- Include new configuration options
- Add usage examples for new features

### API Documentation

If you add new APIs or modify existing ones:
- Update function docstrings
- Add examples to documentation
- Consider creating separate API docs

## Configuration

### Adding New Configuration Options

1. **Add to config.yaml template**
   ```yaml
   new_feature:
     enabled: true
     setting_1: "default_value"
     setting_2: 42
   ```

2. **Add getter methods to ConfigManager**
   ```python
   def get_new_feature_config(self) -> Dict[str, Any]:
       """Get new feature configuration."""
       return self.get('new_feature', {})
   ```

3. **Add validation**
   ```python
   def validate_new_feature_config(self) -> None:
       """Validate new feature configuration."""
       config = self.get_new_feature_config()
       if not isinstance(config.get('setting_2'), int):
           raise ValueError("setting_2 must be an integer")
   ```

## Performance Guidelines

### Optimization

1. **Profile before optimizing**
   ```python
   import cProfile
   import pstats
   
   def profile_function():
       """Profile a function for performance analysis."""
       pr = cProfile.Profile()
       pr.enable()
       function_to_profile()
       pr.disable()
       stats = pstats.Stats(pr)
       stats.sort_stats('cumulative')
       stats.print_stats(10)
   ```

2. **Use appropriate data structures**
   - Use sets for membership testing
   - Use dictionaries for key-value lookups
   - Consider collections.deque for queues

3. **Avoid unnecessary computations**
   - Cache expensive calculations
   - Use lazy evaluation where appropriate

### Memory Management

- Clean up resources in finally blocks
- Use context managers for file operations
- Monitor memory usage with tools like `memory_profiler`

## Release Process

### Version Management

We use semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Breaking changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes (backward compatible)

### Release Checklist

1. **Code Quality**
   - [ ] All tests pass
   - [ ] Code coverage is acceptable
   - [ ] No linting errors
   - [ ] Documentation is updated

2. **Testing**
   - [ ] Manual testing completed
   - [ ] Integration tests pass
   - [ ] Performance tests pass

3. **Documentation**
   - [ ] README is updated
   - [ ] CHANGELOG is updated
   - [ ] API docs are current

4. **Release**
   - [ ] Version is updated
   - [ ] Git tag is created
   - [ ] Release notes are prepared

## Getting Help

### Resources

- **Documentation**: Check the README and inline documentation
- **Issues**: Search existing issues on GitHub
- **Discussions**: Use GitHub Discussions for questions

### Contact

- **Maintainers**: @maintainer1, @maintainer2
- **Community**: Join our Discord/Slack channel

## License

By contributing to this project, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🎉
