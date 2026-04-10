"""
Battery Analysis Agent - Main orchestration module.

This agent uses Claude with tool calling to analyze battery performance data.
It orchestrates a multi-step analysis workflow using specialized tools.
"""

import json
import argparse
from typing import Dict, Any, List
import pandas as pd
from anthropic import Anthropic

from tools import (
    compute_revenue_summary,
    identify_high_price_intervals,
    compare_dispatch,
    analyze_state_of_charge,
    analyze_price_volatility,
    detect_market_regime,
    compute_optimal_soc_trajectory,
    analyze_opportunity_cost,
    get_tool_definitions
)
from config import get_config, validate_config


class BatteryAnalysisAgent:
    """
    An LLM-based agent that analyzes battery performance using specialized tools.
    """
    
    def __init__(self, data_path: str):
        """Initialize the agent with data and configuration."""
        self.config = get_config()
        
        if not validate_config():
            raise ValueError("Invalid configuration. Please set ANTHROPIC_API_KEY.")
        
        self.client = Anthropic(api_key=self.config['api_key'])
        self.data = self._load_data(data_path)
        self.conversation_history = []
        
        # Tool registry - maps tool names to functions
        self.tool_registry = {
            'compute_revenue_summary': compute_revenue_summary,
            'identify_high_price_intervals': identify_high_price_intervals,
            'compare_dispatch': compare_dispatch,
            'analyze_state_of_charge': analyze_state_of_charge,
            'analyze_price_volatility': analyze_price_volatility,
            'detect_market_regime': detect_market_regime,
            'compute_optimal_soc_trajectory': compute_optimal_soc_trajectory,
            'analyze_opportunity_cost': analyze_opportunity_cost
        }
        
        if self.config['verbose']:
            print(f"✓ Loaded {len(self.data)} rows of battery data")
            print(f"✓ Initialized agent with {len(self.tool_registry)} tools")
    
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
            # Pass data and any parameters to the tool
            if tool_input:
                result = tool_func(self.data, **tool_input)
            else:
                result = tool_func(self.data)
            
            if self.config['verbose']:
                print(f"\n🔧 Tool: {tool_name}")
                print(f"   Result: {json.dumps(result, indent=2)}")
            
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
                
                # Execute the tool
                result = self._execute_tool(tool_name, tool_input)
                
                # Format for Claude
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
            Analysis report as a string
        """
        # System prompt that defines the agent's role and workflow
        system_prompt = """You are an expert battery trading analyst with advanced analytical capabilities. Your job is to analyze battery performance data and provide deep, actionable insights.

You have access to 8 specialized analysis tools (4 core + 4 advanced):

**CORE TOOLS (v1.0):**
1. compute_revenue_summary - Overall performance gap
2. identify_high_price_intervals - High-value period analysis  
3. compare_dispatch - Decision comparison
4. analyze_state_of_charge - SOC constraint analysis

**ADVANCED TOOLS (v2.0 - NEW):**
5. analyze_price_volatility - Market uncertainty patterns
6. detect_market_regime - Trading day classification
7. compute_optimal_soc_trajectory - Target SOC management
8. analyze_opportunity_cost - Detailed cost breakdown

**ANALYSIS WORKFLOW:**

Phase 1 - Foundation (use core tools):
- Start with compute_revenue_summary to understand overall gap
- Use identify_high_price_intervals for opportunity analysis
- Apply compare_dispatch to see decision patterns

Phase 2 - Deep Dive (use advanced tools):
- Use detect_market_regime to understand market conditions
- Apply analyze_price_volatility to assess uncertainty
- Use compute_optimal_soc_trajectory for SOC insights
- Apply analyze_opportunity_cost to categorize losses

Phase 3 - Synthesis:
- Consider market regime when making recommendations
- Factor in volatility for risk assessment
- Use optimal SOC trajectory for concrete targets

**OUTPUT REQUIREMENTS:**

**PERFORMANCE GAP**
- Total historical revenue
- Total perfect scenario revenue  
- Revenue gap (absolute and percentage)

**MARKET CONTEXT** (NEW in v2.0)
- Market regime (volatile/stable/trending)
- Price volatility characteristics
- How market conditions affected performance

**PRIMARY DRIVER**
- One main factor explaining the performance gap
- Specific evidence from tool outputs
- Supporting metrics
- How market regime influenced this

**SECONDARY FACTOR**
- One additional contributing factor
- Evidence and metrics
- Interaction with primary driver

**OPPORTUNITY COST BREAKDOWN** (NEW in v2.0)
- Breakdown by type (missed discharge, missed charge, wrong direction)
- Top costliest intervals identified
- Patterns in missed opportunities

**RECOMMENDATIONS**
Provide exactly TWO recommendations. For each:
- Action: What should be done (be specific with SOC targets from tools)
- Reasoning: Why this will help (reference market regime)
- Expected benefit: Quantify the improvement (use opportunity cost data)
- Trade-off: One potential downside
- Market conditions: When this works best

Keep the analysis focused, evidence-based, and practical for a battery trader. Use the market regime and volatility insights to make recommendations more nuanced and context-aware."""

        # Initial user message
        user_message = """Analyze this battery's performance for the day. 

I need to understand:
1. How much revenue was left on the table?
2. What were the main reasons for the performance gap?
3. What should we do differently?

Use your tools to investigate, then provide clear recommendations."""

        # Add initial message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        if self.config['verbose']:
            print("\n" + "="*60)
            print("🤖 Starting Agent Analysis")
            print("="*60)
        
        # Agent loop - continues until Claude provides final answer
        while True:
            # Call Claude with current conversation history
            response = self.client.messages.create(
                model=self.config['model'],
                max_tokens=self.config['max_tokens'],
                system=system_prompt,
                tools=get_tool_definitions(),
                messages=self.conversation_history
            )
            
            # Check if Claude wants to use tools
            if response.stop_reason == "tool_use":
                # Add Claude's response to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response.content
                })
                
                # Execute tools and get results
                tool_results = self._process_tool_calls(response)
                
                # Add tool results to history
                self.conversation_history.append({
                    "role": "user",
                    "content": tool_results
                })
                
            else:
                # Claude has finished - extract final answer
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
        """Save analysis to file."""
        if output_path is None:
            output_path = self.config['output_file']
        
        with open(output_path, 'w') as f:
            f.write("BATTERY PERFORMANCE ANALYSIS\n")
            f.write("="*60 + "\n\n")
            f.write(analysis)
            f.write("\n\n" + "="*60 + "\n")
            f.write("Analysis generated by Battery Analysis Agent v1.0\n")
        
        if self.config['verbose']:
            print(f"\n✓ Analysis saved to: {output_path}")


def main():
    """Main entry point for the agent."""
    parser = argparse.ArgumentParser(
        description='Battery Analysis Agent - Analyze battery trading performance'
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
        # Initialize agent
        agent = BatteryAnalysisAgent(args.data)
        
        # Run analysis
        analysis = agent.analyze()
        
        # Display results
        print("\n" + analysis)
        
        # Save to file
        agent.save_output(analysis, args.output)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
