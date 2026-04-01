# nb2pdf-agent

A LangChain-powered agent that converts Jupyter Notebooks to professional PDF reports.

## Features

- Parse Jupyter Notebooks (`.ipynb`) files
- Analyze notebook structure (markdown cells, code cells, outputs, images, errors)
- Generate beautifully formatted PDFs with:
  - Styled markdown content
  - Syntax-highlighted code blocks
  - Captured output streams
  - Embedded images (plots, charts)
  - Error tracebacks

## Installation

```bash
# Using uv (recommended)
uv sync

# Or using pip
pip install -e .
```

## Requirements

- Python >= 3.11
- Ollama running locally with your preferred model (default: `minimax-m2.5:cloud`)

## Usage

### Convert a Notebook to PDF

```python
from nb2pdf_agent import convert_notebook_to_pdf

# Convert notebook to PDF
result = convert_notebook_to_pdf(
    notebook_path="sample_notebook.ipynb",
    output_pdf="output.pdf"
)
print(result)
```

### Run the Agent Directly

```python
from nb2pdf_agent import create_notebook_to_pdf_agent

agent = create_notebook_to_pdf_agent()
result = agent.invoke({
    "messages": [("user", "Convert sample_notebook.ipynb to output.pdf")]
})
```

## Tools

The agent uses three specialized tools:

| Tool | Description |
|------|-------------|
| `parse_notebook` | Extracts cells, source code, and outputs from `.ipynb` files |
| `analyze_notebook_structure` | Provides summary statistics (cell counts, output types, etc.) |
| `generate_pdf` | Creates a professionally formatted PDF using ReportLab |

## Project Structure

```
.
├── nb2pdf_agent.py       # Main agent implementation
├── tools.py              # Agent tools (parse, analyze, generate)
├── sample_notebook.ipynb # Example notebook for testing
├── pyproject.toml        # Project dependencies
└── README.md            # This file
```

## Configuration

Edit `nb2pdf_agent.py` to change the LLM model:

```python
llm = ChatOllama(
    model="your-model-name",  # Change this
    temperature=0.7,
)
```

## License

MIT License
