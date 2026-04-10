# Quick Start Guide - Battery Analysis Agent

## 🚀 Get Started in 5 Minutes

### Step 1: Set Up Environment

```bash
# Clone the repository
git clone <your-repo-url>
cd battery-analysis-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Set API Key

```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY='sk-ant-...'

# On Windows:
# set ANTHROPIC_API_KEY=sk-ant-...
```

### Step 3: Run Analysis

```bash
# Using the sample data provided
python src/agent.py --data data/sample_data.csv

# Or with your own data
python src/agent.py --data path/to/your/battery_data.csv
```

### Expected Output

The agent will:
1. Load and validate your data ✓
2. Call analysis tools to gather insights 🔧
3. Generate a comprehensive report 📊
4. Save results to `analysis_output.txt` 💾

Example console output:
```
✓ Loaded 1152 rows of battery data
✓ Initialized agent with 4 tools

============================================================
🤖 Starting Agent Analysis
============================================================

🔧 Tool: compute_revenue_summary
   Result: {...}

🔧 Tool: identify_high_price_intervals
   Result: {...}

🔧 Tool: compare_dispatch
   Result: {...}

🔧 Tool: analyze_state_of_charge
   Result: {...}

============================================================
📊 Analysis Complete
============================================================

[Analysis output displayed here]

✓ Analysis saved to: analysis_output.txt
```

## 📊 Understanding the Output

Your analysis will include:

1. **Performance Gap**: How much revenue was missed
2. **Primary Driver**: Main reason for the gap (with evidence)
3. **Secondary Factor**: Additional contributing factor
4. **Two Recommendations**: Actionable steps with expected benefits

## 🧪 Test the Installation

```bash
# Run tests to verify everything works
python -m pytest tests/ -v
```

## 📁 Your Data Format

Your CSV should have these columns:
- `SCENARIO_NAME`: 'historical' or 'perfect'
- `SCHEDULE_TYPE`: 'expected' or 'cleared'
- `START_DATETIME`: Timestamp
- `SOC`: State of charge (%)
- `CHARGE_ENERGY`: Energy charged (MWh)
- `DISCHARGE_ENERGY`: Energy discharged (MWh)
- `PRICE_ENERGY`: Market price ($/MWh)
- `REVENUE`: Revenue ($)

## ⚙️ Customize the Analysis

### Change output file location:
```bash
python src/agent.py --data data/sample_data.csv --output my_analysis.txt
```

### Modify analysis parameters:
Edit `src/config.py`:
```python
PRICE_PERCENTILE_THRESHOLD = 85  # Change from 90 to 85
```

## 🐛 Troubleshooting

**Error: "ANTHROPIC_API_KEY environment variable not set"**
```bash
export ANTHROPIC_API_KEY='your-key-here'
```

**Error: "Missing required columns"**
- Check your CSV has all required columns
- Verify column names match exactly (case-sensitive)

**Error: "No module named 'anthropic'"**
```bash
pip install -r requirements.txt
```

## 📚 Learn More

- See `README.md` for full documentation
- Check `docs/architecture.md` for system design
- View `examples/sample_output.txt` for example analysis

## 🎯 Next Steps

After running your first analysis:

1. **Review the output** - Check if findings make sense
2. **Try different data** - Test with multiple days/batteries
3. **Customize prompts** - Edit system prompt in `src/agent.py`
4. **Add new tools** - Create additional analysis functions

## 💡 Pro Tips

- Start with the sample data to understand output format
- The agent typically makes 4-6 tool calls per analysis
- Analysis takes 30-60 seconds depending on data size
- Check the verbose output to see agent's reasoning

## 🤝 Need Help?

- Read the FAQ in README.md
- Check existing GitHub issues
- Review architecture documentation
- Open a new issue with your question

---

**Ready to analyze some batteries? Let's go! 🔋⚡**
