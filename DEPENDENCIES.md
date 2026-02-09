# 📦 Dependency Management Guide

This document explains the dependency structure for Your Organization GenAI Rebate Assistant and how to install packages for different use cases.

## 🏗️ Dependency Structure

### Three-Layer Architecture

```
setup.py                      ← Package configuration with optional extras
├── requirements.txt          ← Core application dependencies
└── tests/requirements.txt    ← Test-specific dependencies
```

## 📋 Files Overview

### 1. `setup.py` (Root)
**Purpose**: Professional package configuration with optional extras

**Key Features:**
- Reads dependencies from requirements.txt files
- Defines optional extras for different use cases
- Provides CLI entry points
- Includes package metadata for PyPI

**Extras Provided:**
- `test`: Testing framework and tools
- `dev`: Test + code quality tools
- `profiling`: Performance profiling tools
- `docs`: Documentation generation
- `all`: All of the above

### 2. `requirements.txt` (Root)
**Purpose**: Core application dependencies

**Contents:**
- Dash framework
- Databricks clients
- Data processing tools (pandas, plotly)
- Environment loading (python-dotenv)
- HTTP requests

**Size**: ~8 packages

### 3. `tests/requirements.txt` (Tests Folder)
**Purpose**: Test-specific dependencies

**Contents:**
- Testing frameworks (unittest, pytest)
- Web automation (Selenium)
- Mocking tools (responses, pytest-mock)
- Data validation (pandas, numpy)
- Databricks integration
- Optional development and profiling tools

**Size**: ~20+ packages (many optional)

## 🚀 Installation Methods

### Method 1: Recommended - Using setup.py

#### Install for Testing Only
```bash
pip install -e '.[test]'
```

#### Install for Development
Includes testing, code quality, and profiling tools:
```bash
pip install -e '.[dev]'
```

#### Install Everything
```bash
pip install -e '.[all]'
```

#### Install Specific Extras
```bash
pip install -e '.[profiling]'    # Performance profiling
pip install -e '.[docs]'         # Documentation generation
```

> **Note for zsh/bash users**: Use quotes around `.[extras]` to prevent shell globbing errors:
> ```bash
> pip install -e '.[test]'  # ✅ Correct (with quotes)
> pip install -e .[test]     # ❌ Wrong (zsh: no matches found)
> ```

### Method 2: Traditional - Separate Requirements Files

#### Install Core Dependencies
```bash
pip install -r requirements.txt
```

#### Install Test Dependencies
```bash
pip install -r tests/requirements.txt
```

#### Install Both
```bash
pip install -r requirements.txt && pip install -r tests/requirements.txt
```

### Method 3: Development Setup

#### Complete Development Environment
```bash
# Clone repository
git clone <repo-url>
cd genai-data-assistant

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in development mode with all extras
pip install -e '.[all]'
```

## 📊 Dependency Categories

### Core Testing (Always Installed)
| Package | Version | Purpose |
|---------|---------|---------|
| pandas | >=2.0.0 | DataFrame operations |
| requests | >=2.31.0 | HTTP requests |
| databricks-vectorsearch | latest | Vector search |
| python-dotenv | >=1.0.0 | Environment loading |

### Testing Framework (with `[test]`)
| Package | Version | Purpose |
|---------|---------|---------|
| unittest2 | >=1.1.0 | Python testing |
| pytest | >=7.0.0 | Modern test runner |
| pytest-cov | >=4.0.0 | Coverage reporting |
| selenium | >=4.0.0 | Browser automation |

### Mocking & Network (with `[test]`)
| Package | Version | Purpose |
|---------|---------|---------|
| responses | >=0.22.0 | HTTP response mocking |
| requests-mock | >=1.9.0 | Request mocking |
| pytest-mock | >=3.10.0 | Enhanced mocking |

### Development Tools (with `[dev]`)
| Package | Version | Purpose |
|---------|---------|---------|
| black | >=22.0.0 | Code formatting |
| flake8 | >=4.0.0 | Linting |
| mypy | >=0.990 | Type checking |
| pylint | >=2.15.0 | Code analysis |

### Performance Tools (with `[profiling]`)
| Package | Version | Purpose |
|---------|---------|---------|
| memory-profiler | >=0.60.0 | Memory profiling |
| py-spy | >=0.3.0 | Performance profiling |

### Documentation (with `[docs]`)
| Package | Version | Purpose |
|---------|---------|---------|
| sphinx | >=5.0.0 | Documentation |
| sphinx-rtd-theme | >=1.0.0 | ReadTheDocs theme |

## 🎯 Quick Reference

### For Running Tests
```bash
pip install -e '.[test]'
cd tests
python run_all_tests.py
```

### For Development
```bash
pip install -e '.[dev]'
```

### For Performance Analysis
```bash
pip install -e '.[profiling]'
```

### For Documentation
```bash
pip install -e '.[docs]'
```

### Everything
```bash
pip install -e '.[all]'
```

## 🔧 Troubleshooting

### Issue: "No module named 'databricks.vector_search'"

**Solution:**
```bash
pip install databricks-vectorsearch
# Or reinstall test dependencies
pip install -r tests/requirements.txt
```

### Issue: "No module named 'pytest'"

**Solution:**
```bash
pip install -e .[test]
# Or
pip install pytest pytest-cov
```

### Issue: Missing Development Tools

**Solution:**
```bash
pip install -e .[dev]
# Or individually:
pip install black flake8 mypy pylint
```

### Issue: "setup.py not found"

**Solution:**
Make sure you're in the project root directory:
```bash
cd /path/to/genai-data-assistant
pip install -e .[test]
```

## 📝 Adding New Dependencies

### Add to Core Dependencies
1. Edit `requirements.txt` in root
2. Add package with version: `package>=version`
3. No need to update setup.py (it reads requirements.txt)

### Add to Test Dependencies
1. Edit `tests/requirements.txt`
2. Add package with version in appropriate category
3. Update setup.py if creating a new category

### Example Addition
```bash
# In requirements.txt (core)
numpy>=1.24.0

# In tests/requirements.txt
pytest-xdist>=3.0.0  # Add under appropriate category

# Then reinstall
pip install -e .[all]
```

## 🚀 CI/CD Integration

### GitHub Actions Example
```yaml
- name: Install dependencies
  run: |
    pip install -e .[all]

- name: Run tests
  run: |
    cd tests
    python run_all_tests.py
```

### Docker Example
```dockerfile
COPY requirements.txt tests/requirements.txt ./
RUN pip install -e .[test]
```

## 📚 Best Practices

✅ **Do:**
- Use `setup.py` with extras for clean dependency management
- Keep test dependencies separate from core
- Specify version constraints for reproducibility
- Document why each dependency is needed

❌ **Don't:**
- Mix core and test dependencies in one file
- Use `>=` without upper bounds for critical packages
- Install all extras for production deployments
- Update dependencies without testing

## 🔗 Related Files

- `requirements.txt` - Core dependencies
- `tests/requirements.txt` - Test dependencies
- `setup.py` - Package configuration
- `tests/README.md` - Test documentation
- `.env.template` - Environment template

## 📞 Support

For dependency issues:
1. Check this guide
2. Review installation logs
3. Check TROUBLESHOOTING_GUIDE.md
4. Verify Python version (3.11+)

---

**Last Updated**: October 2025
**Python Version**: 3.11+
**Status**: Production Ready ✓
