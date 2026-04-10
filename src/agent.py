"""
Battery Analysis Agent v3.0 - Final Version

Enhanced with:
- 12 total analysis tools (4 core + 4 advanced + 4 premium)
- Three-phase analysis workflow
- Performance scoring and grading
- Risk assessment
- Automated optimization recommendations
- Comprehensive reporting
"""

import json
import argparse
from typing import Dict, Any, List
import pandas as pd
from anthropic import Anthropic

from tools import (
    # V1.0 Core
    compute_revenue_summary,
    identify_high_price_intervals,
    compare_dispatch,
    analyze_state_of_charge,
    # V2.0 Advanced
    analyze_price_volatility,
    detect_market_regime,
    compute_optimal_soc_trajectory,
    analyze_opportunity_cost,
    # V3.0 Premium
    generate_performance_report,
    identify_trading_patterns,
    calculate_risk_metrics,
    generate_optimization_recommendations,
    get_tool_definitions
)
from config import get_config, validate_config


class BatteryAnalysisAgent:
    """
    LLM-based agent for comprehensive battery performance analysis.
    Version 3.0 - Final Release
    """
    
    def __init__(self, data_path: str):
        """Initialize the agent with data and configuration."""
        self.config = get_config()
        
        if not validate_config():
            raise ValueError("Invalid configuration. Please set ANTHROPIC_API_KEY.")
        
        self.client = Anthropic(api_key=self.config['api_key'])
        self.data = self._load_data(data_path)
        self.conversation_history = []
        
        # Tool registry - all 12 tools
        self.tool_registry = {
            # V1.0
            'compute_revenue_summary': compute_revenue_summary,
            'identify_high_price_intervals': identify_high_price_intervals,
            'compare_dispatch': compare_dispatch,
            'analyze_state_of_charge': analyze_state_of_charge,
            # V2.0
            'analyze_price_volatility': analyze_price_volatility,
            'detect_market_regime': detect_market_regime,
            'compute_optimal_soc_trajectory': compute_optimal_soc_trajectory,
            'analyze_opportunity_cost': analyze_opportunity_cost,
            # V3.0
            'generate_performance_report': generate_performance_report,
            'identify_trading_patterns': identify_trading_patterns,
            'calculate_risk_metrics': calculate_risk_metrics,
            'generate_optimization_recommendations': generate_optimization_recommendations
        }
        
        if self.config['verbose']:
            print(f"✓ Loaded {len(self.data)} rows of battery data")
            print(f"✓ Initialized agent with {len(self.tool_registry)} tools")
            print(f"  - 4 Core tools (v1.0)")
            print(f"  - 4 Advanced tools (v2.0)")
            print(f"  - 4 Premium tools (v3.0)")
    
    def _load_data(self, data_path: str) -> pd.DataFrame:
        """Load and validate battery data."""
        try:
            data = pd.read_csv(data_path)
            required_cols = ['SCENARIO_NAME', 'SCHEDULE_TYPE', 'START_DATETIME', 
                           'SOC', 'CHARGE_ENERGY', 'DISCHARGE_ENERGY', 
                           'PRICE_ENERGY', 'REVENUE']
            
            missing = set(required_cols) - set(data.columns)
            if missing:
                raise ValueError(f"Missing required columns: {missing}")
            
            return data
        except Exception as e:
            raise ValueError(f"Failed to load data: {e}")
    
    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool and return its results."""
        if tool_name not in self.tool_registry:
            return {"error": f"Unknown tool: {tool_name}"}
        
        tool_func = self.tool_registry[tool_name]
        
        try:
            if tool_input:
                result = tool_func(self.data, **tool_input)
            else:
                result = tool_func(self.data)
            
            if self.config['verbose']:
                print(f"\n🔧 Tool: {tool_name}")
                print(f"   Result: {json.dumps(result, indent=2)[:200]}...")
            
            return result
        except Exception as e:
            return {"error": str(e)}
    
    def _process_tool_calls(self, message) -> List[Dict[str, Any]]:
        """Process all tool calls in a message and return results."""
        tool_results = []
        
        for content_block in message.content:
            if content_block.type == "tool_use":
                tool_name = content_block.name
                tool_input = content_block.input
                
                result = self._execute_tool(tool_name, tool_input)
                
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": content_block.id,
                    "content": json.dumps(result)
                })
        
        return tool_results
    
    def analyze(self) -> str:
        """
        Run the complete battery analysis workflow.
        
        Returns:
            Comprehensive analysis report
        """
        # Enhanced system prompt for v3.0
        system_prompt = """You are an expert battery trading analyst and optimization consultant. Your job is to provide comprehensive, actionable insights.

You have access to 12 specialized analysis tools organized in three tiers:

**TIER 1 - CORE TOOLS (V1.0):** Foundation Analysis
1. compute_revenue_summary - Overall performance gap
2. identify_high_price_intervals - High-value period analysis
3. compare_dispatch - Decision comparison
4. analyze_state_of_charge - SOC constraint analysis

**TIER 2 - ADVANCED TOOLS (V2.0):** Market Context
5. analyze_price_volatility - Market uncertainty patterns
6. detect_market_regime - Trading day classification
7. compute_optimal_soc_trajectory - Target SOC management
8. analyze_opportunity_cost - Detailed loss breakdown

**TIER 3 - PREMIUM TOOLS (V3.0 - NEW):** Intelligence & Optimization
9. generate_performance_report - Comprehensive metrics with scores & grades
10. identify_trading_patterns - Temporal behavior analysis
11. calculate_risk_metrics - Risk assessment (price, revenue, operational)
12. generate_optimization_recommendations - Prioritized action plan

**ANALYSIS WORKFLOW (Three Phases):**

Phase 1 - Foundation & Context (Tools 1-8):
- Start with generate_performance_report for executive summary
- Use detect_market_regime to understand conditions
- Apply compute_revenue_summary for gap analysis
- Use identify_high_price_intervals for opportunities
- Apply analyze_opportunity_cost for loss categorization

Phase 2 - Deep Analysis (Tools 1-11):
- Use identify_trading_patterns for behavior insights
- Apply calculate_risk_metrics for risk assessment
- Use compute_optimal_soc_trajectory for targets
- Combine analyze_price_volatility with risk metrics

Phase 3 - Optimization (Tool 12):
- Use generate_optimization_recommendations for action plan
- This tool synthesizes all prior analyses

**OUTPUT REQUIREMENTS:**

**EXECUTIVE SUMMARY**
- Performance grade (from generate_performance_report)
- Key metrics dashboard
- Overall assessment

**PERFORMANCE GAP ANALYSIS**
- Total revenues (historical vs perfect)
- Gap amount and percentage
- Breakdown by category (from opportunity_cost)

**MARKET CONTEXT**
- Market regime and confidence
- Volatility characteristics
- Risk assessment summary

**BEHAVIORAL ANALYSIS**
- Trading patterns identified
- Time-of-day behaviors
- Price-action correlation

**PRIMARY DRIVER**
- Main factor with evidence
- Quantified impact
- Market context influence

**SECONDARY FACTOR**
- Contributing factor with evidence
- Supporting metrics
- Interaction with primary driver

**RISK ASSESSMENT**
- Price risk level
- Operational risks
- Revenue volatility
- Overall risk score

**OPTIMIZATION ROADMAP** (from generate_optimization_recommendations)
- Prioritized recommendations (Top 3)
- Expected benefits quantified
- Implementation difficulty
- Quick wins highlighted

Keep the analysis comprehensive yet focused. Use performance scores, grades, and risk levels for clarity. Reference specific tool outputs as evidence."""

        user_message = """Analyze this battery's performance for the day.

Provide a comprehensive analysis including:
1. Performance grade and key metrics
2. Revenue gap analysis with breakdown
3. Market conditions and risk assessment
4. Trading patterns and behaviors
5. Root cause analysis (primary + secondary drivers)
6. Prioritized optimization roadmap

Use all available tools to build a complete picture."""

        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        if self.config['verbose']:
            print("\n" + "="*60)
            print("🤖 Starting Enhanced Agent Analysis (v3.0)")
            print("="*60)
        
        # Agent loop
        while True:
            response = self.client.messages.create(
                model=self.config['model'],
                max_tokens=self.config['max_tokens'],
                system=system_prompt,
                tools=get_tool_definitions(),
                messages=self.conversation_history
            )
            
            if response.stop_reason == "tool_use":
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response.content
                })
                
                tool_results = self._process_tool_calls(response)
                
                self.conversation_history.append({
                    "role": "user",
                    "content": tool_results
                })
                
            else:
                final_answer = ""
                for block in response.content:
                    if hasattr(block, 'text'):
                        final_answer += block.text
                
                if self.config['verbose']:
                    print("\n" + "="*60)
                    print("📊 Analysis Complete")
                    print("="*60)
                
                return final_answer
    
    def save_output(self, analysis: str, output_path: str = None):
        """Save analysis to file with enhanced formatting."""
        if output_path is None:
            output_path = self.config['output_file']
        
        with open(output_path, 'w') as f:
            f.write("="*80 + "\n")
            f.write("BATTERY PERFORMANCE ANALYSIS - COMPREHENSIVE REPORT\n")
            f.write("="*80 + "\n")
            f.write(f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Analysis System: Battery Analysis Agent v3.0 (Final)\n")
            f.write(f"Tools Used: 12 specialized analysis tools\n")
            f.write("="*80 + "\n\n")
            f.write(analysis)
            f.write("\n\n" + "="*80 + "\n")
            f.write("End of Report\n")
            f.write("="*80 + "\n")
        
        if self.config['verbose']:
            print(f"\n✓ Analysis saved to: {output_path}")


def main():
    """Main entry point for the agent."""
    parser = argparse.ArgumentParser(
        description='Battery Analysis Agent v3.0 - Final Version'
    )
    parser.add_argument(
        '--data',
        type=str,
        required=True,
        help='Path to battery data CSV file'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output file path (default: analysis_output.txt)'
    )
    
    args = parser.parse_args()
    
    try:
        agent = BatteryAnalysisAgent(args.data)
        
        analysis = agent.analyze()
        
        print("\n" + analysis)
        
        agent.save_output(analysis, args.output)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
