# Contributing to Battery Analysis Agent

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## 🌟 How to Contribute

### Reporting Bugs

1. Check if the bug already exists in [Issues](../../issues)
2. If not, create a new issue with:
   - Clear, descriptive title
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version, etc.)
   - Sample data if applicable (anonymized)

### Suggesting Enhancements

1. Check the [VERSION_ROADMAP.md](VERSION_ROADMAP.md) to see if it's already planned
2. Open an issue labeled `enhancement` with:
   - Use case description
   - Expected benefits
   - Proposed implementation (if you have ideas)

### Contributing Code

1. **Fork the repository**
2. **Create a feature branch from `dev`**
   ```bash
   git checkout dev
   git pull origin dev
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the code style guide below
   - Add tests for new functionality
   - Update documentation as needed

4. **Test thoroughly**
   ```bash
   python -m pytest tests/ -v
   ```

5. **Commit with clear messages**
   ```bash
   git commit -m "Add: New tool for X analysis
   
   - Implements Y functionality
   - Adds tests for Z
   - Updates documentation"
   ```

6. **Push and create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```
   - Open PR against `dev` branch (not `main`)
   - Describe changes clearly
   - Reference any related issues

## 📝 Code Style Guide

### Python Style

Follow PEP 8 with these specifics:

```python
# Good: Type hints
def analyze_data(data: pd.DataFrame, threshold: float = 0.9) -> Dict[str, Any]:
    """
    Analyze battery data.
    
    Args:
        data: Battery performance DataFrame
        threshold: Analysis threshold (default: 0.9)
    
    Returns:
        Dictionary with analysis results
    """
    pass

# Good: Descriptive variable names
historical_revenue = hist_data['REVENUE'].sum()

# Avoid: Single letter variables (except loop counters)
h = hist_data['REVENUE'].sum()  # Bad
```

### Tool Design Principles

When creating new tools:

1. **Single Responsibility**
   ```python
   # Good: One focused function
   def compute_peak_performance(data: pd.DataFrame) -> Dict[str, Any]:
       """Calculate metrics for peak price periods only."""
       pass
   
   # Avoid: Multiple unrelated tasks
   def analyze_everything(data: pd.DataFrame) -> Dict[str, Any]:
       """Calculate revenue, SOC, prices, and make recommendations."""
       pass
   ```

2. **Structured Output**
   ```python
   # Good: Consistent dictionary keys
   return {
       'metric_name': value,
       'metric_description': "What this means",
       'supporting_data': {...}
   }
   
   # Avoid: Inconsistent or unclear keys
   return {'x': value, 'stuff': [...], 'other': {...}}
   ```

3. **Clear Documentation**
   ```python
   def new_tool(data: pd.DataFrame) -> Dict[str, Any]:
       """
       One-line description of what the tool does.
       
       This tool is useful when analyzing X because Y.
       It returns metrics about Z.
       
       Args:
           data: Battery performance data with required columns
       
       Returns:
           Dictionary containing:
           - key1: description
           - key2: description
       """
   ```

### Testing Requirements

All new tools must have tests:

```python
def test_new_tool(sample_data):
    """Test new_tool with sample data."""
    result = new_tool(sample_data)
    
    # Test output structure
    assert 'expected_key' in result
    
    # Test value types
    assert isinstance(result['expected_key'], float)
    
    # Test value ranges
    assert 0 <= result['expected_key'] <= 100
```

## 🔧 Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/battery-analysis-agent.git
cd battery-analysis-agent

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/battery-analysis-agent.git

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install in development mode
pip install -r requirements.txt
pip install pytest pytest-cov  # Testing tools

# Run tests
pytest tests/ -v --cov=src
```

## 📋 Pull Request Checklist

Before submitting a PR, ensure:

- [ ] Code follows style guidelines
- [ ] Tests added for new functionality
- [ ] All tests pass (`pytest tests/ -v`)
- [ ] Documentation updated (README, docstrings)
- [ ] CHANGELOG.md updated with your changes
- [ ] PR targets `dev` branch, not `main`
- [ ] Commit messages are clear and descriptive
- [ ] No merge conflicts with `dev`

## 🌿 Branch Strategy

```
main
  └─ dev
      ├─ feature/new-tool
      ├─ feature/enhanced-analysis
      └─ bugfix/fix-soc-calculation
```

- `main`: Stable releases only
- `dev`: Active development (PR target)
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `hotfix/*`: Critical fixes for production

## 📦 Adding a New Tool

Complete example workflow:

### 1. Design the Tool

```python
# In src/tools.py

def analyze_price_volatility(data: pd.DataFrame, window: int = 12) -> Dict[str, Any]:
    """
    Calculate price volatility over rolling windows.
    
    Useful for identifying periods of price uncertainty that may
    require different dispatch strategies.
    
    Args:
        data: Battery performance data
        window: Rolling window size in intervals (default: 12 = 1 hour)
    
    Returns:
        Dictionary containing:
        - avg_volatility: Mean volatility across the day
        - max_volatility: Highest volatility period
        - volatile_intervals: Count of high-volatility periods
        - volatility_revenue_correlation: How volatility affects revenue
    """
    cleared_data = data[data['SCHEDULE_TYPE'] == 'cleared'].copy()
    
    # Calculate rolling standard deviation of prices
    prices = cleared_data.sort_values('START_DATETIME')['PRICE_ENERGY']
    volatility = prices.rolling(window=window).std()
    
    return {
        'avg_volatility': round(volatility.mean(), 2),
        'max_volatility': round(volatility.max(), 2),
        'volatile_intervals': int((volatility > volatility.quantile(0.75)).sum()),
        'volatility_revenue_correlation': round(
            volatility.corr(cleared_data.sort_values('START_DATETIME')['REVENUE']),
            3
        )
    }
```

### 2. Add Tool Definition

```python
# In src/tools.py, in get_tool_definitions()

{
    "name": "analyze_price_volatility",
    "description": "Calculates price volatility metrics to identify periods of high uncertainty. Returns average volatility, max volatility period, count of volatile intervals, and correlation with revenue.",
    "input_schema": {
        "type": "object",
        "properties": {
            "window": {
                "type": "integer",
                "description": "Rolling window size in intervals (default 12)",
                "default": 12
            }
        },
        "required": []
    }
}
```

### 3. Register in Agent

```python
# In src/agent.py, in __init__()

from tools import analyze_price_volatility  # Add import

self.tool_registry['analyze_price_volatility'] = analyze_price_volatility
```

### 4. Write Tests

```python
# In tests/test_tools.py

def test_analyze_price_volatility(sample_data):
    """Test price volatility analysis."""
    result = analyze_price_volatility(sample_data)
    
    assert 'avg_volatility' in result
    assert 'max_volatility' in result
    assert 'volatile_intervals' in result
    assert 'volatility_revenue_correlation' in result
    
    assert result['avg_volatility'] >= 0
    assert result['max_volatility'] >= result['avg_volatility']
    assert -1 <= result['volatility_revenue_correlation'] <= 1
```

### 5. Update Documentation

```python
# Update README.md with the new tool
# Update docs/architecture.md if it changes the system
```

### 6. Create PR

```bash
git checkout -b feature/price-volatility-tool
git add src/tools.py src/agent.py tests/test_tools.py
git commit -m "Add: Price volatility analysis tool

- Implements rolling volatility calculation
- Identifies high-uncertainty periods
- Tests volatility-revenue correlation
- Includes unit tests and documentation"
git push origin feature/price-volatility-tool
```

## 🐛 Bug Fix Process

1. Create issue describing the bug
2. Create branch: `bugfix/issue-number-description`
3. Fix the bug
4. Add test to prevent regression
5. PR against `dev` with "Fixes #issue-number"

## 📚 Documentation Updates

- Keep README.md current with features
- Update QUICKSTART.md for new workflows
- Add to VERSION_ROADMAP.md if planning future work
- Update docstrings for all code changes
- Keep examples/ directory current

## ⚖️ Code Review Process

Reviewers check for:
- Code quality and style
- Test coverage
- Documentation completeness
- No breaking changes (unless major version)
- Performance implications
- Security considerations

## 🎯 Priority Labels

Issues and PRs are labeled:
- `critical`: Security or data loss issues
- `bug`: Something isn't working
- `enhancement`: New feature request
- `documentation`: Documentation improvements
- `good first issue`: Good for newcomers
- `help wanted`: Community input needed

## 💬 Communication

- **Issues**: For bugs and feature requests
- **Discussions**: For questions and ideas
- **PR comments**: For code-specific discussions

## 🙏 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Credited in release notes
- Mentioned in related documentation

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Battery Analysis Agent!** 🔋⚡
