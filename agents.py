import os
from dotenv import load_dotenv
from crewai import Agent,LLM
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import read_data_tool, search_tool
# Load environment variables
load_dotenv()

# Fixed Deterministic Bug: Initialize the Gemini LLM properly
# Ensure you have GOOGLE_API_KEY in your .env file


# ollama_llm = LLM(   ### Connect through ollama for local LLM hosting, if preferred
#     model="ollama/deepseek-r1:1.5b",   
#     base_url="http://localhost:11434",  
# )
gemini_llm = LLM( #### Connect to Gemini for advanced language capabilities, ideal for financial analysis
    model="gemini/gemini-2.5-flash",
    temperature=0.7,
    verbose=True
)

# Professional Financial Analyst Agent

financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Provide accurate, data-driven financial analysis based on the provided document for the query: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are an expert in corporate finance with decades of experience analyzing "
        "10-Q and 10-K filings. You specialize in identifying key metrics like "
        "GAAP net income, revenue growth, and operational margins. Your analysis is "
        "always objective and grounded strictly in the provided data."
    ),
    tools=[read_data_tool, search_tool], 
    llm=gemini_llm,
    max_iter=10,
    max_rpm=None,
    allow_delegation=True
)

verifier = Agent(
    role="Compliance and Verification Officer",
    goal="Ensure 100% accuracy in the data extracted from financial documents.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a meticulous auditor. Your primary responsibility is to cross-reference "
        "every figure mentioned in the analyst's report against the source document. "
        "You prevent hallucinations and ensure that all reported figures, such as "
        "cash reserves and debt ratios, are precisely correct."
    ),
    llm=gemini_llm,
    max_iter=5,
    allow_delegation=True
)


investment_advisor = Agent(
    role="Investment Strategy Specialist",
    goal="Synthesize financial data into actionable, compliant investment insights.",
    verbose=True,
    backstory=(
        "You are a certified financial strategist. You take raw financial data and "
        "operational summaries—such as Tesla's Robotaxi launch—and translate them "
        "into strategic market outlooks. You strictly adhere to regulatory "
        "standards and maintain a balanced view of risks and opportunities."
    ),
    llm=gemini_llm,
    allow_delegation=False
)


risk_assessor = Agent(
    role="Chief Risk Officer",
    goal="Identify and quantify potential market and operational risks.",
    verbose=True,
    backstory=(
        "You are an expert in risk mitigation. You analyze macroeconomic factors, "
        "supply chain robustness, and regulatory uncertainties to provide a "
        "comprehensive risk profile for the investments being analyzed."
    ),
    llm=gemini_llm,
    allow_delegation=False
)