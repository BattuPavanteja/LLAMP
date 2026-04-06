from mistralai.client import Mistral
from backend.config import MISTRAL_API_KEY

client = Mistral(api_key=MISTRAL_API_KEY)

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_materials_project",
            "description": "Use this tool to find specific materials properties like band gap, density, space group, or mp-id for a given chemical formula (e.g., GaN, Si3N4) strictly from the Materials Project database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "formula": {
                        "type": "string",
                        "description": "The chemical formula of the material."
                    }
                },
                "required": ["formula"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "pymatgen_structure_expert",
            "description": "Use this tool for deep structural analysis of a specific material ID. It provides exact lattice constants, space group symbols, and centrosymmetry details using Pymatgen.",
            "parameters": {
                "type": "object",
                "properties": {
                    "material_id": {
                        "type": "string",
                        "description": "The exact Materials Project ID (e.g., 'mp-149')."
                    }
                },
                "required": ["material_id"]
            }
        }
    }
]
