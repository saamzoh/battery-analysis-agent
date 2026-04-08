# Changelog

All notable changes to the Battery Analysis Agent project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned for v2.0
- Enhanced price pattern analysis
- Advanced SOC optimization strategies
- Market regime detection
- Additional analysis tools

## [1.0.0] - 2026-01-26

### Added
- Initial release of Battery Analysis Agent
- Core agent architecture with tool-based analysis
- Four fundamental analysis tools:
  - `compute_revenue_summary`: Revenue gap calculation
  - `identify_high_price_intervals`: High-price period analysis
  - `compare_dispatch`: Dispatch decision comparison
  - `analyze_state_of_charge`: SOC pattern analysis
- Command-line interface for running analyses
- Comprehensive documentation:
  - README with full project overview
  - QUICKSTART guide for quick setup
  - Architecture documentation
  - Contributing guidelines
  - Version roadmap
- Unit tests for all tools
- Example output samples
- Git repository structure with main and dev branches
- MIT License

### Features
- Single-day battery performance analysis
- Historical vs perfect scenario comparison
- Evidence-based driver identification
- Actionable trading recommendations
- Structured JSON-based tool outputs
- Multi-step agent workflow using Claude API

### Documentation
- Installation and setup instructions
- Usage examples and tutorials
- API documentation for tools
- Development guidelines
- Roadmap for future versions (v2.0-v4.0)

### Technical Details
- Python 3.8+ support
- Anthropic Claude API integration (Sonnet 4)
- Pandas for data manipulation
- Pytest for testing
- Modular, extensible architecture

## Notes

### Version Numbering
- **Major version (X.0.0)**: Significant new features or breaking changes
- **Minor version (1.X.0)**: New features, backward compatible
- **Patch version (1.0.X)**: Bug fixes and minor improvements

### Release Process
1. Development happens on `dev` branch
2. Features merged to `dev` via PR
3. Stable `dev` merged to `main` for release
4. Version tag created on `main`
5. CHANGELOG updated with release notes

---

[Unreleased]: https://github.com/username/battery-analysis-agent/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/username/battery-analysis-agent/releases/tag/v1.0.0
