import json
from backend.llm import client, tools
from backend.retriever import search_materials_project, pymatgen_structure_expert

available_tools = {
    "search_materials_project": search_materials_project,
    "pymatgen_structure_expert": pymatgen_structure_expert
}

AGENT_MAPPING = {
    "search_materials_project": ("Materials Project API", "Materials Project Retrieval Sub-Agent"),
    "pymatgen_structure_expert": ("Pymatgen Struct API", "Pymatgen Structure Sub-Agent")
}

def generate_answer(question: str) -> dict:
    messages = [
        {
            "role": "system", 
            "content": """You are LLaMP, a strict, zero-hallucination Materials Expert. You have two experts: a Retrieval Expert for broad searches and a Pymatgen Expert for deep structural analysis. If a search returns low-symmetry P1 structures or 0 eV bandgaps, use the Pymatgen Expert on the most stable MP-ID to verify the true crystal symmetry.

CRITICAL RULES:
1. You MUST ALWAYS use the available tools to query data based on user requests.
2. For basic material property or finding the MP-ID based on a chemical formula, use 'search_materials_project'.
3. For detailed symmetry, lattice parameters, or asking about a specific MP-ID, use 'pymatgen_structure_expert'.
4. You must ONLY base your answer on the EXACT data provided in the tool's response. 
5. DO NOT use your internal training knowledge to provide properties, synthesis recipes, or historical data.
6. If the tool indicates 'ERROR_NO_DATA' or 'ERROR_CONNECTION', you MUST reply exactly: "I can only provide answers based on the data available in the Materials Project API. Unfortunately, no relevant data could be found or verified for your query."
7. Do NOT attempt to guess, estimate, or pull from external literature under any circumstance."""
        },
        {
            "role": "user", 
            "content": question
        }
    ]

    used_models = ["Mistral AI (mistral-large-latest)"]
    sub_agents = ["Master Reasoning Sub-Agent"]
    sources = []

    try:
        response = client.chat.complete(
            model="mistral-large-latest",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        
        message = response.choices[0].message
        messages.append(message)

        if message.tool_calls:
            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                if function_name in available_tools:
                    function_to_call = available_tools[function_name]
                    tool_result = function_to_call(**function_args)
                    
                    if function_name in AGENT_MAPPING:
                        api_name, agent_name = AGENT_MAPPING[function_name]
                        if api_name not in used_models:
                            used_models.append(api_name)
                        if agent_name not in sub_agents:
                            sub_agents.append(agent_name)
                        
                    sources.append(f"[Via {agent_name} / {function_name}]\nArgs: {function_args}\nResult:\n{tool_result}\n")

                    messages.append({
                        "role": "tool",
                        "name": function_name,
                        "content": tool_result,
                        "tool_call_id": tool_call.id
                    })
            
            final_response = client.chat.complete(
                model="mistral-large-latest",
                messages=messages
            )
            return {
                "answer": final_response.choices[0].message.content,
                "sources": sources,
                "models": used_models,
                "sub_agents": sub_agents
            }
            
        else:
            return {
                "answer": message.content,
                "sources": sources,
                "models": used_models,
                "sub_agents": sub_agents
            }

    except Exception as e:
        return {
            "answer": f"Agent Error: {str(e)}",
            "sources": [],
            "models": used_models,
            "sub_agents": sub_agents
        }
