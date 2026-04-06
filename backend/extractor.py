from backend.llm import generate_answer
import re

def extract_material(query: str) -> str:
    """Extract chemical formula from natural language query using the LLM."""
    prompt = f"Extract ONLY the chemical formula of the material from the following query. If none is found, return the word NONE. Query: '{query}'. Provide ONLY the formula text (e.g. SiC, Fe2O3) and absolutely no other words."
    response = generate_answer("Extract single formula. Ignore punctuation.", prompt)
    
    # basic cleanup 
    formula = response.strip().strip("'\".").split()[-1] 
    if formula.upper() == "NONE":
        return ""
    return formula