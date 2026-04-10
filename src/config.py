"""
Configuration settings for Battery Analysis Agent v3.0 - Final Version
"""

import os
from typing import Dict, Any

# API Configuration
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
MODEL_NAME = "claude-sonnet-4-20250514"
MAX_TOKENS = 8192  # Increased for comprehensive reports

# Analysis Configuration
PRICE_PERCENTILE_THRESHOLD = 90
SOC_ANALYSIS_BINS = 10
MIN_REVENUE_THRESHOLD = 10.0

# Output Configuration
OUTPUT_FILE = 'analysis_output.txt'
VERBOSE = True

def get_config() -> Dict[str, Any]:
    """Returns the complete configuration."""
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
