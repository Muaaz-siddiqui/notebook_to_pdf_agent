import os
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_agent
from langchain_core.runnables import RunnablePassthrough
from tools import parse_notebook, analyze_notebook_structure, generate_pdf

def create_notebook_to_pdf_agent():
    """Create an agent that can convert Jupyter notebooks to PDF."""

    llm = ChatOllama(
        model="minimax-m2.5:cloud",
        temperature=0.7,
    )


    tools = [parse_notebook, analyze_notebook_structure, generate_pdf]

    system_prompt = """You are an expert assistant that converts Jupyter Notebooks to professional PDF reports.

Your task is to:
1. Parse the provided notebook file
2. Analyze its structure to understand the content
3. Generate a well-formatted PDF with all markdown, code, and outputs

Be systematic and use the tools in the correct order.
Always provide the full path to files when using tools."""

    # Create agent using the new create_agent API (langchain 0.3.x)
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt
    )

    return agent

def convert_notebook_to_pdf(notebook_path: str, output_pdf: str = "output.pdf"):
    """Convert a Jupyter notebook to PDF using the agent."""

    agent = create_notebook_to_pdf_agent()

    input_text = f"""
    Please convert the Jupyter notebook at '{notebook_path}' to a PDF file at '{output_pdf}'.

    Follow these steps:
    1. Parse the notebook to extract all cells
    2. Analyze the structure to understand what we're working with
    3. Generate a professional PDF with proper formatting
    """

    # The new create_agent uses "messages" key instead of "input" and "agent_scratchpad"
    result = agent.invoke({
        "messages": [("user", input_text)]
    })

    return result


if __name__ == "__main__":
    # Test the agent with the sample notebook
    notebook_path = "sample_notebook.ipynb"
    output_pdf = "output.pdf"

    print(f"Converting '{notebook_path}' to PDF...")
    result = convert_notebook_to_pdf(notebook_path, output_pdf)
    print("Conversion complete!")
    print(f"Result: {result}")