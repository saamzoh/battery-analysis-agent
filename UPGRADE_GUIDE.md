# Upgrade Guide: v1.0 → v2.0

## Quick Upgrade (5 Minutes)

### For Users

**If you just want to use v2.0:**

```bash
# Pull latest changes
git checkout dev
git pull origin dev

# That's it! Run as normal
python src/agent.py --data data/sample_data.csv
```

No configuration changes needed. The agent automatically uses all new tools.

---

## What Changed

### ✅ Backward Compatible
- All v1.0 tools work exactly the same
- Same data format (CSV with same columns)
- Same command-line interface
- Same output file location

### ➕ Additions
- 4 new analysis tools
- Enhanced system prompt
- More detailed output sections
- Additional tests

### 📊 What You'll See Differently

**v1.0 Output Structure:**
```
PERFORMANCE GAP
PRIMARY DRIVER
SECONDARY FACTOR
RECOMMENDATIONS (2)
```

**v2.0 Output Structure:**
```
PERFORMANCE GAP
MARKET CONTEXT ← NEW
PRIMARY DRIVER
SECONDARY FACTOR
OPPORTUNITY COST BREAKDOWN ← NEW
RECOMMENDATIONS (2) ← Enhanced with specific targets
```

---

## New Features Explained

### 1. Market Context Section

**What it is:**
Analysis of market conditions using regime detection and volatility analysis.

**What you get:**
- Market regime classification (Volatile/Stable/Moderate)
- Confidence score
- Price trend direction
- Volatility metrics

**Why it matters:**
Provides context for understanding why certain strategies failed or succeeded.

**Example:**
```
Market Regime: VOLATILE (Confidence: 87.3%)
- Coefficient of variation: 24.8%
- Price trend: Upward trending
- Volatile intervals: 38 out of 144 (26% of day)
```

### 2. Opportunity Cost Breakdown

**What it is:**
Categorization of revenue losses by type.

**What you get:**
- Breakdown by category:
  - Missed discharge (didn't discharge enough when should)
  - Missed charge (didn't charge enough when should)
  - Wrong direction (did opposite of optimal)
- Top 10 costliest intervals identified
- Percentage contribution of each category

**Why it matters:**
Know exactly WHERE and WHY money was lost, enabling targeted fixes.

**Example:**
```
By Category:
- Missed Discharge: $2,105.34 (65%)
- Wrong Direction: $843.12 (26%)
- Missed Charge: $296.77 (9%)

Top 10 Costliest Intervals: $1,456 (45% of total gap)
```

### 3. Enhanced Recommendations

**What changed:**
- Specific SOC targets (not just "manage SOC better")
- Market regime considerations
- Volatility-based thresholds
- Quantified benefits using opportunity cost data

**v1.0 Example:**
> "Reduce target SOC from ~50% to 35-40% during moderate price periods"

**v2.0 Example:**
> "In volatile markets (CV > 20%), target 35-40% SOC during low-price periods. For this specific day: maintain 45% SOC before 2 PM peak, discharge to 25-28% during 2-4 PM. Could recover $900-1,200 of opportunity cost."

---

## Feature Comparison

| Feature | v1.0 | v2.0 |
|---------|------|------|
| **Analysis Tools** | 4 tools | 8 tools |
| **Market Context** | ❌ None | ✅ Regime + Volatility |
| **SOC Guidance** | General advice | Specific targets |
| **Loss Analysis** | Aggregate gap | Categorized breakdown |
| **Recommendations** | Generic | Context-aware |
| **Volatility Awareness** | ❌ No | ✅ Yes |
| **Regime Detection** | ❌ No | ✅ Yes |
| **Opportunity Costs** | ❌ No | ✅ By category |
| **Analysis Time** | ~60 seconds | ~60 seconds |
| **Tool Calls** | 4-6 calls | 6-10 calls |

---

## For Developers

### New Tool Functions

If you're importing tools directly:

```python
# v1.0
from src.tools import (
    compute_revenue_summary,
    identify_high_price_intervals,
    compare_dispatch,
    analyze_state_of_charge
)

# v2.0 (add these)
from src.tools import (
    # All v1.0 tools still available, plus:
    analyze_price_volatility,
    detect_market_regime,
    compute_optimal_soc_trajectory,
    analyze_opportunity_cost
)
```

### Custom System Prompts

If you customized the system prompt in v1.0:

**Location:** `src/agent.py` - `analyze()` method

**What changed:**
- Two-phase workflow structure added
- References to new tools
- Enhanced output requirements

**Migration:**
1. Save your custom prompt
2. Review new v2.0 prompt structure
3. Merge your customizations with new two-phase structure
4. Add references to new tools if you want agent to use them

### Custom Tools

No changes needed! Your custom tools from v1.0 still work:

```python
# Your custom tool from v1.0
def my_custom_tool(data: pd.DataFrame) -> Dict[str, Any]:
    """Still works in v2.0!"""
    return results

# Register it the same way
self.tool_registry['my_custom_tool'] = my_custom_tool
```

---

## Testing

### Run Tests

```bash
# All tests (v1.0 + v2.0 tools)
python -m pytest tests/ -v

# Just v2.0 tools
python -m pytest tests/test_tools.py::test_analyze_price_volatility -v
python -m pytest tests/test_tools.py::test_detect_market_regime -v
python -m pytest tests/test_tools.py::test_compute_optimal_soc_trajectory -v
python -m pytest tests/test_tools.py::test_analyze_opportunity_cost -v
```

### Expected Results
```
tests/test_tools.py::test_compute_revenue_summary PASSED
tests/test_tools.py::test_identify_high_price_intervals PASSED
tests/test_tools.py::test_compare_dispatch PASSED
tests/test_tools.py::test_analyze_state_of_charge PASSED
tests/test_tools.py::test_analyze_price_volatility PASSED
tests/test_tools.py::test_detect_market_regime PASSED
tests/test_tools.py::test_compute_optimal_soc_trajectory PASSED
tests/test_tools.py::test_analyze_opportunity_cost PASSED

8 passed
```

---

## Troubleshooting

### Issue: Import Error

```
ImportError: cannot import name 'analyze_price_volatility'
```

**Solution:**
```bash
# Make sure you're on the right branch
git checkout dev
git pull origin dev

# Verify version
python -c "from src import __version__; print(__version__)"
# Should show: 2.0.0
```

### Issue: Agent Not Using New Tools

**Check:**
1. Are you on dev branch? `git branch`
2. Is version 2.0.0? Check `src/__init__.py`
3. Are tools registered? Check `src/agent.py` - tool_registry

**Solution:**
```bash
git status  # Verify you're on dev
git log --oneline -1  # Should see "Version 2.0 - Enhanced Analytics"
```

### Issue: Different Output Than Expected

**This is normal!** v2.0 produces more detailed output.

**v1.0:** ~30-40 lines of analysis  
**v2.0:** ~60-80 lines with additional sections

If you prefer v1.0 output, you can:
1. Checkout v1.0 tag: `git checkout v1.0.0`
2. Or modify system prompt to skip new tools

---

## Migration Timeline

### Recommended Approach

**Week 1: Testing**
- Run v2.0 on historical data
- Compare insights with v1.0
- Validate tool outputs

**Week 2: Parallel Running**
- Run both v1.0 and v2.0
- Use v2.0 insights to inform decisions
- Keep v1.0 as baseline

**Week 3: Full Migration**
- Switch to v2.0 as primary
- Archive v1.0 analyses for reference

**Week 4: Optimization**
- Tune based on v2.0 recommendations
- Monitor improvement
- Iterate on strategies

---

## Rollback Plan

If you need to go back to v1.0:

```bash
# Option 1: Checkout v1.0 tag (if you tagged it)
git checkout v1.0.0

# Option 2: Checkout commit before v2.0
git checkout abe6400  # Last v1.0 commit

# Option 3: Create v1.0 branch
git checkout -b v1.0-stable abe6400
```

---

## FAQ

**Q: Do I need to retrain anything?**  
A: No. v2.0 uses the same LLM (Claude) with new tools. No training needed.

**Q: Will my old data files work?**  
A: Yes! Same CSV format, same columns. 100% compatible.

**Q: Is v2.0 slower?**  
A: No. Analysis time is roughly the same (~60 seconds).

**Q: Can I disable new tools?**  
A: Yes. Remove them from `tool_registry` in `src/agent.py`.

**Q: Do I need new dependencies?**  
A: No. requirements.txt unchanged (pandas, numpy, anthropic).

**Q: Can I use only some v2.0 tools?**  
A: Yes. Customize `tool_registry` to include only desired tools.

**Q: Is my API key still valid?**  
A: Yes. Same Anthropic API, same key.

---

## Support

- **Issues:** GitHub Issues
- **Questions:** Check CONTRIBUTING.md
- **Docs:** README.md, RELEASE_NOTES_v2.0.md
- **Examples:** examples/sample_output_v2.0.txt

---

## Summary

✅ **Easy upgrade** - Just pull latest code  
✅ **Backward compatible** - v1.0 still works  
✅ **Same performance** - No slowdown  
✅ **Better insights** - 4 new tools  
✅ **Tested** - All tests passing  

**Upgrade now to get market-aware, context-sensitive battery analysis!**

---

Version 2.0.0 | January 26, 2026
