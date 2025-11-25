import os
import requests
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser

def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found")
    return ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=api_key)

def verify_claim(query):
    """
    Searches the web using Tavily API to verify the claim.
    Returns the search results context.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        print("Error: TAVILY_API_KEY not found.")
        return None
        
    try:
        # Direct REST API call
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": api_key,
            "query": query,
            "search_depth": "basic",
            "include_answer": False,
            "max_results": 3
        }
        
        response = requests.post(url, json=payload, timeout=10) # 10s timeout
        
        if response.status_code == 200:
            data = response.json()
            # Aggregate context
            context = []
            if 'results' in data:
                for result in data['results']:
                    context.append(f"Source: {result['url']}\nContent: {result['content']}")
            return "\n\n".join(context)
        else:
            print(f"Tavily API Error: {response.status_code} - {response.text}")
            return None

    except Exception as e:
        print(f"Error verifying claim: {e}")
        return None

def judge_claim(claim, evidence):
    """
    Compares the claim against the evidence to determine its validity.
    Returns a dictionary: {'status': 'VERIFIED'|'HALLUCINATION'|'UNVERIFIABLE', 'reasoning': '...', 'correction': '...', 'source': '...'}
    """
    if not evidence:
        return {
            "status": "UNVERIFIABLE",
            "reasoning": "No evidence found to verify this claim.",
            "correction": None,
            "source": None
        }

    llm = get_llm()
    parser = JsonOutputParser()
    
    template = """
    You are an impartial judge. Compare the following CLAIM against the provided EVIDENCE.
    
    CLAIM: "{claim}"
    
    EVIDENCE:
    {evidence}
    
    Task:
    1. Determine if the claim is supported by the evidence.
    2. Assign a status:
       - VERIFIED: The claim is factually accurate according to the evidence.
       - HALLUCINATION: The claim contradicts the evidence.
       - UNVERIFIABLE: The evidence is insufficient or irrelevant.
    3. Provide a brief reasoning.
    4. If HALLUCINATION, provide the correct information based on the evidence.
    5. Cite the most relevant Source URL from the evidence.
    
    Output JSON format:
    {{
        "status": "VERIFIED" | "HALLUCINATION" | "UNVERIFIABLE",
        "reasoning": "...",
        "correction": "..." (or null if Verified/Unverifiable),
        "source": "..." (URL)
    }}
    """
    
    prompt = PromptTemplate(
        template=template,
        input_variables=["claim", "evidence"],
    )
    
    chain = prompt | llm | parser
    
    try:
        result = chain.invoke({"claim": claim, "evidence": evidence})
        return result
    except Exception as e:
        print(f"Error judging claim: {e}")
        return {
            "status": "ERROR",
            "reasoning": str(e),
            "correction": None,
            "source": None
        }
