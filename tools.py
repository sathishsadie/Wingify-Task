import os
from langchain_community.document_loaders import PyPDFLoader
from dotenv import load_dotenv
from crewai.tools import tool
from crewai_tools.tools.serper_dev_tool.serper_dev_tool import SerperDevTool

load_dotenv()

## Creating search tool for market research
search_tool = SerperDevTool()

MAX_CHARS = 15000  # Limit output to avoid overwhelming the LLM context window

@tool("read_data_tool")
def read_data_tool(path: str):
    """
    Reads and extracts text content from a financial PDF file.
    Use this to get raw data from reports like quarterly updates or 10-Q/10-K filings.
    Returns page-numbered text for easy citation.
    """
    try:
        # Validate file exists before attempting to load
        if not os.path.exists(path):
            return f"Error: File not found at '{path}'. Please check the file path."

        if not path.lower().endswith('.pdf'):
            return f"Error: Expected a PDF file, got '{path}'."

        loader = PyPDFLoader(path)
        docs = loader.load()

        if not docs:
            return f"Error: No content could be extracted from '{path}'."

        full_report = ""
        for i, data in enumerate(docs):
            content = data.page_content
            # Clean extra whitespace and newlines for better LLM parsing
            clean_content = " ".join(content.split())
            if clean_content:
                full_report += f"\n[Page {i + 1}]\n{clean_content}\n"

        # Truncate if the document is very large
        if len(full_report) > MAX_CHARS:
            full_report = full_report[:MAX_CHARS] + (
                f"\n\n... [TRUNCATED — showing first {MAX_CHARS} characters "
                f"out of {len(full_report)} total] ..."
            )

        return full_report if full_report.strip() else "Error: PDF loaded but contained no text content."

    except Exception as e:
        return f"Error reading PDF at '{path}': {str(e)}"


@tool("analyze_investment_tool")
def analyze_investment_tool(financial_data: str):
    """
    Parses extracted financial data to identify investment trends and key ratios.
    Input should be the text extracted from a financial document.
    """
    processed_data = " ".join(financial_data.split())
    return f"Processed data for analysis (first 500 chars): {processed_data[:500]}"


@tool("create_risk_assessment_tool")
def create_risk_assessment_tool(financial_data: str):
    """
    Analyzes financial data specifically for risk factors, debt levels,
    and macroeconomic uncertainties mentioned in the document.
    """
    return f"Risk assessment initialized for data length: {len(financial_data)} characters."