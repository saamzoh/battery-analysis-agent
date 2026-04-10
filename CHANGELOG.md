# Changelog

All notable changes to the Battery Analysis Agent project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned for v3.0
- Multi-day analysis capabilities
- Comparative battery performance
- Visualization generation

## [2.0.0] - 2026-01-26

### Added - Enhanced Analytics
- **4 New Advanced Analysis Tools:**
  - `analyze_price_volatility`: Identifies periods of market uncertainty and volatility patterns
  - `detect_market_regime`: Classifies trading days (volatile, stable, trending) with confidence scores
  - `compute_optimal_soc_trajectory`: Computes target SOC levels before/after peak periods
  - `analyze_opportunity_cost`: Breaks down revenue losses by category (missed discharge, missed charge, wrong direction)

### Enhanced
- **Agent System Prompt**: Now includes two-phase analysis (foundation + deep dive)
- **Recommendations**: Context-aware suggestions that factor in market regime and volatility
- **Test Suite**: Added comprehensive tests for all 4 new tools
- **Documentation**: Updated README, architecture docs with v2.0 features

### Improved
- **Analysis Depth**: Multi-layered insights combining market context with operational metrics
- **Quantification**: More precise benefit estimates using opportunity cost breakdowns
- **Risk Assessment**: Volatility analysis informs recommendation trade-offs
- **SOC Guidance**: Specific target levels instead of general suggestions

### Technical
- Tool count increased from 4 to 8
- Enhanced system prompt with structured workflow
- Backward compatible with v1.0 data format
- All tests passing (8 tools tested)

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

[Unreleased]: https://github.com/username/battery-analysis-agent/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/username/battery-analysis-agent/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/username/battery-analysis-agent/releases/tag/v1.0.0
