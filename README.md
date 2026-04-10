# Battery Analysis Agent 🔋

An LLM-based agentic system for analyzing battery storage performance in electricity markets. This system compares historical battery operations against perfect-foresight scenarios to identify optimization opportunities and provide actionable trading recommendations.

**Current Version: 2.0.0** - Enhanced Analytics

## 📋 Overview

This project analyzes battery dispatch decisions by:
- Comparing actual historical performance vs. perfect-foresight scenarios
- Quantifying revenue gaps and missed opportunities
- **NEW v2.0:** Detecting market regimes and volatility patterns
- **NEW v2.0:** Computing optimal SOC trajectories
- **NEW v2.0:** Analyzing opportunity costs by category
- Identifying key performance drivers through structured tool-based analysis
- Generating actionable recommendations for battery traders

## 🆕 What's New in v2.0

### Enhanced Analytics
- **Price Volatility Analysis** - Identify periods of market uncertainty
- **Market Regime Detection** - Classify trading days (volatile/stable/trending)
- **Optimal SOC Trajectory** - Compute target SOC levels for peak periods
- **Opportunity Cost Breakdown** - Categorize losses by type

### Improved Recommendations
- Context-aware suggestions based on market regime
- Specific SOC targets from trajectory analysis
- Quantified benefits using opportunity cost data
- Risk assessment factoring in volatility

## 🗂️ Project Structure

```
battery-analysis-agent/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
├── src/                     # Source code
│   ├── __init__.py
│   ├── agent.py             # Main agent orchestration
│   ├── tools.py             # 8 analysis tools (4 core + 4 advanced)
│   └── config.py            # Configuration settings
├── data/                    # Data directory (add your CSV files here)
│   └── .gitkeep
├── examples/                # Example outputs
│   └── sample_output.txt
├── tests/                   # Unit tests
│   └── test_tools.py
└── docs/                    # Additional documentation
    └── architecture.md
```

## 🚀 Version Roadmap

### Version 2.0 (Current - Enhanced Analytics) ✅
- 8 analysis tools (4 core + 4 advanced)
- Price volatility analysis
- Market regime detection
- Optimal SOC trajectory computation
- Opportunity cost breakdown
- Context-aware recommendations

### Version 1.0 (Base Model) ✅
- Core agent with basic tool suite
- Revenue gap analysis
- Simple driver identification
- Basic recommendations

### Version 3.0 (Planned)
- Multi-day analysis capabilities
- Comparative battery performance
- Advanced visualization tools

### Version 4.0 (Final)
- Real-time monitoring capabilities
- Predictive performance modeling
- API integration for live data

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Anthropic API key

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd battery-analysis-agent
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up API key**
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
# On Windows: set ANTHROPIC_API_KEY=your-api-key-here
```

## 📊 Data Format

The system expects CSV files with the following columns:
- `SCENARIO_NAME`: 'historical' or 'perfect'
- `SCHEDULE_TYPE`: 'expected' or 'cleared'
- `START_DATETIME`: Interval timestamp
- `SOC`: State of charge (%)
- `CHARGE_ENERGY`: Energy charged (MWh)
- `DISCHARGE_ENERGY`: Energy discharged (MWh)
- `PRICE_ENERGY`: Market price ($/MWh)
- `REVENUE`: Revenue for interval ($)

## 🎯 Usage

### Basic Usage

```bash
python src/agent.py --data data/battery_data.csv
```

### With Custom Output

```bash
python src/agent.py --data data/battery_data.csv --output results.txt
```

### Example

```bash
# Copy your data file
cp /path/to/your/data.csv data/battery_data.csv

# Run analysis
python src/agent.py --data data/battery_data.csv

# View results
cat analysis_output.txt
```

## 🔧 How It Works

### Agent Architecture

The system uses a tool-based agentic approach:

1. **Tool Suite**: The agent has access to 8 specialized analysis tools:
   
   **Core Tools (v1.0):**
   - `compute_revenue_summary`: Calculates total revenues and gaps
   - `identify_high_price_intervals`: Finds high-value trading opportunities
   - `compare_dispatch`: Analyzes dispatch decision differences
   - `analyze_state_of_charge`: Examines SOC patterns and constraints
   
   **Advanced Tools (v2.0 - NEW):**
   - `analyze_price_volatility`: Identifies market uncertainty periods
   - `detect_market_regime`: Classifies trading day conditions
   - `compute_optimal_soc_trajectory`: Determines target SOC levels
   - `analyze_opportunity_cost`: Breaks down losses by category

2. **Workflow**: The agent orchestrates a multi-step analysis:
   ```
   Load Data → Revenue Analysis → Price Pattern Analysis → 
   Dispatch Comparison → SOC Analysis → Synthesize Findings → 
   Generate Recommendations
   ```

3. **Tool Usage**: Instead of processing raw data directly, the agent:
   - Calls tools to extract specific insights
   - Receives structured tool outputs
   - Reasons over tool results to form conclusions
   - Builds evidence-based recommendations

### Example Workflow

```python
# Agent thinks: "I need to understand the revenue gap"
tool_result = agent.call_tool('compute_revenue_summary', data)

# Agent receives: {'historical': $12,345, 'perfect': $15,678, 'gap': $3,333}
# Agent reasons: "Gap is $3,333 (21% opportunity). Need to find why..."

# Agent thinks: "Let me check high-price periods"
tool_result = agent.call_tool('identify_high_price_intervals', data)

# ... continues structured analysis
```

## 📈 Example Output

See `examples/sample_output.txt` for a complete example analysis.

**Sample Insights:**
```
Performance Gap: $3,245 (21.3% missed revenue)

Primary Driver: Suboptimal dispatch during peak price periods
- Evidence: 45% of gap occurs in top 10% price intervals
- Battery discharged only 60% of optimal amount during peaks

Secondary Factor: Conservative SOC management
- Maintained 15% higher average SOC than optimal
- Limited discharge capacity during high-value periods

Recommendations:
1. Implement price-responsive dispatch thresholds
2. Optimize SOC targets based on price forecasts
```

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_tools.py -v
```

## 📝 Development Guide

### Adding New Tools

1. Define tool function in `src/tools.py`:
```python
def new_analysis_tool(data: pd.DataFrame) -> dict:
    """Tool description for the agent."""
    # Implementation
    return results
```

2. Register tool in `src/agent.py`:
```python
self.tools['new_analysis_tool'] = new_analysis_tool
```

3. Update tool descriptions for the agent

### Code Style

- Follow PEP 8 guidelines
- Use type hints
- Document all functions with docstrings
- Keep tools focused and single-purpose

## 🤝 Contributing

1. Create a feature branch from `dev`
2. Make your changes
3. Test thoroughly
4. Submit PR to `dev` branch
5. Stable features merge from `dev` to `main`

## 📄 License

MIT License - see LICENSE file for details

## 🐛 Troubleshooting

**Issue**: API key not found
```bash
# Solution: Export your API key
export ANTHROPIC_API_KEY='your-key'
```

**Issue**: Module not found
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**Issue**: Data format error
```bash
# Solution: Verify CSV has required columns
python -c "import pandas as pd; print(pd.read_csv('data/your_file.csv').columns.tolist())"
```

## 📞 Support

For questions or issues:
- Open an issue on GitHub
- Check existing issues for solutions
- Review `docs/architecture.md` for technical details

## 🙏 Acknowledgments

Built for battery storage optimization in electricity markets.
