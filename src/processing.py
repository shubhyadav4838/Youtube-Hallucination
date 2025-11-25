import os
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser

def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found")
    return ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=api_key)

def extract_claims(text_chunk):
    """
    Extracts objective, verifiable claims from a text chunk.
    Returns a list of dictionaries: [{'claim': '...', 'timestamp': '...'}]
    """
    llm = get_llm()
    
    parser = JsonOutputParser()
    
    template = """
    You are a fact-checker assistant. Your task is to identify objective, verifiable factual claims from the following video transcript chunk.
    
    Rules:
    1. Extract ONLY claims that can be verified with a search engine (e.g., historical facts, statistics, scientific claims, release dates).
    2. IGNORE opinions, subjective statements, self-promotion, and common knowledge.
    3. IGNORE future predictions unless they are specific scheduled events.
    4. Output the result as a JSON list of objects, where each object has a "claim" field.
    
    Transcript Chunk:
    {text}
    
    Return ONLY the JSON list. If no claims are found, return an empty list [].
    """
    
    prompt = PromptTemplate(
        template=template,
        input_variables=["text"],
    )
    
    chain = prompt | llm | parser
    
    try:
        result = chain.invoke({"text": text_chunk})
        return result
    except Exception as e:
        print(f"Error extracting claims: {e}")
        return []

def generate_search_query(claim):
    """
    Converts a claim into a search-optimized query.
    """
    llm = get_llm()
    
    template = """
    You are a search expert. Convert the following claim into a simple, effective Google search query to verify it.
    
    Claim: {claim}
    
    Return ONLY the search query string, nothing else.
    """
    
    prompt = PromptTemplate(
        template=template,
        input_variables=["claim"],
    )
    
    chain = prompt | llm
    
    try:
        result = chain.invoke({"claim": claim})
        return result.content.strip()
    except Exception as e:
        print(f"Error generating query: {e}")
        return claim # Fallback to the claim itself
