# Battery Analysis Agent - Architecture

## System Overview

The Battery Analysis Agent is an LLM-based agentic system that uses Claude with tool calling to perform structured analysis of battery storage performance data.

## Architecture Principles

### 1. Tool-Based Analysis
Instead of passing raw data to the LLM, the agent uses specialized tools that:
- Extract specific insights from the data
- Return structured, focused results
- Enable the agent to reason step-by-step
- Reduce token usage and improve accuracy

### 2. Multi-Step Workflow
The agent follows a deliberate analysis workflow:
```
Data Load → Revenue Analysis → Price Pattern Analysis → 
Dispatch Comparison → SOC Analysis → Synthesis → Recommendations
```

### 3. Evidence-Based Conclusions
All findings must be supported by:
- Specific tool outputs
- Quantitative metrics
- Clear cause-effect relationships

## Component Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     User Interface                       │
│                   (Command Line)                         │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  Agent Controller                        │
│                   (agent.py)                             │
│  • Orchestrates workflow                                │
│  • Manages conversation with Claude                     │
│  • Handles tool execution                               │
└────────┬───────────────────────────────┬────────────────┘
         │                               │
         ▼                               ▼
┌──────────────────┐          ┌──────────────────────────┐
│   Claude API     │          │     Tool Registry        │
│  (Anthropic)     │          │     (tools.py)           │
│                  │          │                          │
│ • Reasoning      │          │ • compute_revenue_       │
│ • Tool calling   │◄─────────┤   summary                │
│ • Synthesis      │          │ • identify_high_price_   │
│                  │          │   intervals              │
└──────────────────┘          │ • compare_dispatch       │
                              │ • analyze_state_of_      │
                              │   charge                 │
                              └───────────┬──────────────┘
                                          │
                                          ▼
                              ┌──────────────────────────┐
                              │    Data Layer            │
                              │  (pandas DataFrame)      │
                              │                          │
                              │ • Historical scenario    │
                              │ • Perfect scenario       │
                              │ • 5-min intervals        │
                              └──────────────────────────┘
```

## Tool Design

Each tool follows this pattern:

```python
def tool_name(data: pd.DataFrame, **params) -> Dict[str, Any]:
    """
    Tool description for the agent.
    
    Args:
        data: Battery performance data
        **params: Optional parameters
    
    Returns:
        Dictionary with structured results
    """
    # 1. Filter/transform data
    # 2. Compute metrics
    # 3. Return structured dictionary
```

### Tool Guidelines
- **Single Responsibility**: Each tool answers one specific question
- **Structured Output**: Always return dictionaries with consistent keys
- **Self-Contained**: No dependencies between tools
- **Documented**: Clear descriptions for the agent to understand when to use

## Agent Workflow

### Phase 1: Initialization
```python
agent = BatteryAnalysisAgent(data_path)
# Loads data, validates schema, initializes tools
```

### Phase 2: Analysis Loop
```python
while not complete:
    # 1. Claude decides which tool to use
    response = claude.messages.create(...)
    
    # 2. Agent executes requested tools
    if response.stop_reason == "tool_use":
        results = execute_tools(response.content)
        
    # 3. Results fed back to Claude
    conversation.append(tool_results)
    
    # 4. Claude synthesizes or requests more tools
```

### Phase 3: Synthesis
- Claude reviews all tool outputs
- Identifies primary and secondary drivers
- Generates evidence-based recommendations

## Data Flow

```
CSV File
   ↓
pandas DataFrame
   ↓
Tool Functions (filtered views)
   ↓
Structured Dictionaries
   ↓
JSON to Claude
   ↓
Claude's Analysis
   ↓
Final Report
```

## Extension Points

### Adding New Tools

1. **Create tool function** in `tools.py`:
```python
def new_tool(data: pd.DataFrame) -> Dict[str, Any]:
    # Implementation
    return results
```

2. **Add to tool definitions**:
```python
{
    "name": "new_tool",
    "description": "What it does and when to use it",
    "input_schema": {...}
}
```

3. **Register in agent**:
```python
self.tool_registry['new_tool'] = new_tool
```

### Customizing Analysis

- **System prompt**: Modify in `agent.py` to change analysis focus
- **Tool parameters**: Add configuration to `config.py`
- **Output format**: Customize in `agent.save_output()`

## Future Enhancements (v2.0+)

### Planned Features
- Multi-day analysis with trend detection
- Market regime classification
- Real-time monitoring capabilities
- Visualization generation
- API endpoints for integration
- Database backend for historical analysis

### Technical Improvements
- Parallel tool execution
- Caching of repeated calculations
- Streaming responses for long analyses
- Error recovery and retry logic
- Performance profiling and optimization

## Performance Considerations

### Token Usage
- Tools reduce token usage by 60-80% vs. raw data prompts
- Structured outputs more predictable than free-form analysis

### Response Time
- Typical analysis: 30-60 seconds
- Dominated by LLM API calls (5-10 calls)
- Tool execution: <1 second total

### Accuracy
- Tool-based approach reduces hallucination
- Quantitative metrics provide verification
- Multi-step reasoning improves insight quality

## Testing Strategy

### Unit Tests
- Test each tool independently
- Verify output structure and ranges
- Edge cases (empty data, extreme values)

### Integration Tests
- Full agent workflow
- Tool calling sequence
- Output format validation

### Validation
- Compare with manual analysis
- Verify arithmetic accuracy
- Check recommendation feasibility

## Security & Privacy

- API keys via environment variables
- No data sent to external services except Anthropic
- Local data processing
- Output files controlled by user

## Dependencies

- `anthropic`: Claude API client
- `pandas`: Data manipulation
- `numpy`: Numerical operations
- Minimal dependencies by design

## Configuration

Centralized in `config.py`:
- API settings
- Analysis parameters
- Tool thresholds
- Output preferences

## Error Handling

```python
try:
    result = tool_function(data)
except Exception as e:
    return {"error": str(e)}
```

Graceful degradation:
- Tool errors don't crash the agent
- Agent can adapt to partial tool failures
- Clear error messages for debugging

## Deployment

### Local Deployment
```bash
python src/agent.py --data data/file.csv
```

### Future: API Deployment
```python
from battery_agent import BatteryAnalysisAgent
agent = BatteryAnalysisAgent(data)
results = agent.analyze()
```

## Version History

- **v1.0**: Base implementation with 4 core tools
- **v2.0**: (Planned) Enhanced analysis features
- **v3.0**: (Planned) Multi-day and comparative analysis
- **v4.0**: (Planned) Real-time monitoring

## Contributing

See README.md for contribution guidelines.
