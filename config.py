"""
Configuration settings for the Battery Analysis Agent.
"""

import os
from typing import Dict, Any

# API Configuration
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
MODEL_NAME = "claude-sonnet-4-20250514"
MAX_TOKENS = 4096

# Analysis Configuration
PRICE_PERCENTILE_THRESHOLD = 90  # Top 10% of prices considered "high"
SOC_ANALYSIS_BINS = 10  # Number of bins for SOC analysis
MIN_REVENUE_THRESHOLD = 10.0  # Minimum revenue to consider significant

# Tool Configuration
TOOL_DESCRIPTIONS: Dict[str, str] = {
    'compute_revenue_summary': 'Calculates total revenue for historical and perfect scenarios, returns the gap and percentage difference.',
    'identify_high_price_intervals': 'Identifies intervals with prices above specified percentile and analyzes dispatch behavior during these periods.',
    'compare_dispatch': 'Compares discharge/charge decisions between historical and perfect scenarios to identify missed opportunities.',
    'analyze_state_of_charge': 'Analyzes SOC patterns, constraints, and how they limited optimal dispatch decisions.'
}

# Output Configuration
OUTPUT_FILE = 'analysis_output.txt'
VERBOSE = True

def get_config() -> Dict[str, Any]:
    """Returns the complete configuration as a dictionary."""
    return {
        'api_key': ANTHROPIC_API_KEY,
        'model': MODEL_NAME,
        'max_tokens': MAX_TOKENS,
        'price_threshold': PRICE_PERCENTILE_THRESHOLD,
        'soc_bins': SOC_ANALYSIS_BINS,
        'min_revenue': MIN_REVENUE_THRESHOLD,
        'output_file': OUTPUT_FILE,
        'verbose': VERBOSE
    }

def validate_config() -> bool:
    """Validates that required configuration is present."""
    if not ANTHROPIC_API_KEY:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set")
        print("Please set it with: export ANTHROPIC_API_KEY='your-key-here'")
        return False
    return True
