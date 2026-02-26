## Importing libraries and files
from crewai import Task
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import read_data_tool

# Initialize tool reference
read_tool = read_data_tool

## 1. Document Verification Task
verification = Task(
    description=(
        "Read the financial document located at '{path}' using the read_data_tool. "
        "Confirm that it is a valid financial report. Identify the company name, "
        "the reporting period, and the document type (e.g., quarterly update, 10-Q, 10-K, annual report). "
        "If the document is not financial in nature, flag this immediately."
    ),
    expected_output=(
        "A verification summary confirming the document's authenticity, including "
        "the company name, the reporting period, and the document type."
    ),
    agent=verifier,
    tools=[read_tool]
)

## 2. Core Financial Analysis Task
analyze_financial_document = Task(
    description=(
        "Using the verified document content, analyze the financial data for the query: {query}. "
        "Extract key metrics such as Total Revenue, Net Income, Operating Margin, "
        "Cash Position, and Debt levels. Compare these figures to the previous period "
        "where available to determine growth or decline trends."
    ),
    expected_output=(
        "A structured financial summary in Markdown with a 'Key Metrics' table. "
        "Include specific numeric data points, percentage changes, and year-over-year comparisons."
    ),
    agent=financial_analyst,
    tools=[read_tool],
    context=[verification]  # Chain: receives the verifier's output for context
)

## 3. Investment Strategy Task
investment_analysis = Task(
    description=(
        "Based on the financial analysis results, provide a professional investment outlook. "
        "Identify key growth drivers, operational highlights, and strategic initiatives. "
        "Analyze how the operating margin and revenue trends impact long-term profitability. "
        "Address the user's query: {query}"
    ),
    expected_output=(
        "An investment recommendation report detailing opportunities, risks, "
        "and a clear buy/hold/sell perspective grounded in the financial data."
    ),
    agent=investment_advisor,
    context=[analyze_financial_document]  # Chain: receives the analyst's output
)

## 4. Comprehensive Risk Assessment Task
risk_assessment = Task(
    description=(
        "Based on the financial analysis results, evaluate all risk factors present in the document. "
        "Identify specific risks related to market conditions, regulatory environment, "
        "competitive landscape, operational challenges, and macroeconomic uncertainties. "
        "Address relevance to the user's query: {query}"
    ),
    expected_output=(
        "A detailed risk profile categorizing risks as high, medium, or low. "
        "Cite specific data points or document sections to support each risk assessment."
    ),
    agent=risk_assessor,
    context=[analyze_financial_document]  # Chain: receives the analyst's output
)