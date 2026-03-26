# Test Generator Agent

This repository implements a test-generation agent for multiple languages (Java + Python) and text transformation by external API.

The agent scans source files and generates unit/system test skeletons into `generated-tests/`.

## Features

- ✅ Single text transformation
- ✅ Batch processing for multiple texts
- ✅ Error handling and validation
- ✅ Logging and debugging
- ✅ Unit tests included
- ✅ Type hints for better code clarity

## Installation

1. **Clone or download the project:**
   ```bash
   cd c:\Users\MuthuKumaran\AIProject
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (optional):**
   ```bash
   copy .env.example .env
   # Edit .env with your configuration if needed
   ```

## Quick Start

### 1. Basic Usage - Single Text Transformation

```python
from agent import TextTransformationAgent

# Initialize the agent
agent = TextTransformationAgent()

# Transform text
text = "hey john can you review the report by tomorrow thanks"
result = agent.transform_text(text, option="professional")

if result:
    print(result['transformedText'])
    print(result['option'])
```

### 2. Batch Transformation

```python
from agent import TextTransformationAgent

agent = TextTransformationAgent()

texts = [
    "hey john can you review the report by tomorrow thanks",
    "yo what's up let me know asap",
    "hi can we meet next week"
]

results = agent.batch_transform(texts, option="professional")

for idx, result in enumerate(results):
    if result:
        print(f"Text {idx + 1}: {result['transformedText']}")
```

### 3. Run Examples

```bash
python agent.py
```

## API Details

- **Endpoint:** `https://ais-dev-7gweucrwrzylji2pnsniym-449642126692.asia-east1.run.app/api/transform`
- **Method:** POST
- **Content-Type:** application/json
- **Timeout:** 30 seconds

### Request Format

```json
{
  "text": "The raw email content you want to transform",
  "option": "professional"
}
```

### Response Format

```json
{
  "transformedText": "Dear John,\n\nCould you please review the report by tomorrow?\n\nThank you,\n[Your Name]",
  "option": "professional"
}
```

## Testing

Run the unit tests:

```bash
python -m pytest test_agent.py -v
```

Or using unittest:

```bash
python -m unittest test_agent.py -v
```

## API Class Reference

### TextTransformationAgent

#### Constructor
```python
TextTransformationAgent(api_url=None)
```
Initialize the agent with optional custom API URL.

#### Methods

**`transform_text(text, option="professional")`**
- Transforms a single text
- Returns: Dictionary with 'transformedText' and 'option', or None on failure

**`batch_transform(texts, option="professional")`**
- Transforms multiple texts
- Returns: List of transformation results

## Error Handling

The agent handles the following error scenarios:

- Connection errors
- API timeouts (30 seconds)
- Invalid API responses
- Invalid input validation
- JSON parsing errors

All errors are logged with detailed messages.

## Logging

The agent uses Python's built-in logging module. Logs include:

- Request/response information
- Error details
- Processing status

Change log level in the code:
```python
logging.basicConfig(level=logging.DEBUG)  # For detailed logs
```

## Project Structure

```
test-generator/  # (rename from AIProject)
├── agent.py              # Main agent implementation
├── test_agent.py         # Unit tests
├── requirements.txt      # Python dependencies
├── .env.example          # Environment configuration template
└── README.md             # This file
```

## Using from another project

1. Copy `agent.py` and optionally `test_agent.py` into your target project directory.
2. Install dependencies:

```bash
pip install -r requirements.txt
``` 

3. In your project, import and run:

```python
from agent import UniversalTestGeneratorAgent

agent = UniversalTestGeneratorAgent(project_root='.')
agent.write_tests()
agent.run_system_tests()
```

4. Resulting tests appear under `generated-tests/`.

No need to fully integrate; the agent can be reused as a standalone module.

## Requirements

- Python 3.7+
- requests library
- python-dotenv (optional, for environment configuration)

## Troubleshooting

### Connection Timeout
- Check your internet connection
- Verify the API endpoint is accessible
- Increase timeout value if needed

### Invalid Response
- Verify the API endpoint is correct
- Check the request format matches the API specification
- Review the API logs for errors

### Import Errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Verify Python path is set correctly

## License

This project is provided as-is for use in transforming email content and text.

## Support

For issues or questions, please check:
1. The logs for error messages
2. Unit tests for usage examples
3. API endpoint documentation
