from mp_api.client import MPRester
from backend.config import MP_API_KEY
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
import numpy as np

def search_materials_project(formula: str) -> str:
    "Searches the Materials Project for a given chemical formula to find bandgap and density."
    try:
        with MPRester(MP_API_KEY) as mpr:
            docs = mpr.materials.summary.search(
                formula=formula, 
                fields=["material_id", "formula_pretty", "band_gap", "density", "symmetry", "energy_above_hull", "is_stable"]
            )
            
            if not docs:
                return f"ERROR_NO_DATA: No data found in Materials Project Database for '{formula}'. Do NOT guess properties."
            
            # Sort by energy_above_hull so most stable materials appear first
            docs.sort(key=lambda d: getattr(d, 'energy_above_hull', float('inf')) if getattr(d, 'energy_above_hull', None) is not None else float('inf'))
            
            result_str = f"Materials Project Database Results for {formula} (Sorted by stability):\n"
            for i, doc in enumerate(docs[:3]): 
                result_str += f"{i+1}. MP-ID: {doc.material_id}\n"
                result_str += f"   Formula: {doc.formula_pretty}\n"
                result_str += f"   Is Stable: {getattr(doc, 'is_stable', 'Unknown')}\n"
                result_str += f"   Energy Above Hull: {getattr(doc, 'energy_above_hull', 'Unknown')} eV/atom\n"
                result_str += f"   Band Gap: {doc.band_gap} eV\n"
                result_str += f"   Density: {doc.density} g/cm³\n"
                result_str += f"   Space Group: {doc.symmetry.symbol} (Number: {doc.symmetry.number})\n"
                result_str += "-" * 20 + "\n"
                
            return result_str
            
    except Exception as e:
        return f"ERROR_CONNECTION: API Error while fetching data for {formula}: {str(e)}"

def pymatgen_structure_expert(material_id: str) -> str:
    "Fetches 3D structure by MP-ID and returns detailed symmetry and lattice parameters."
    try:
        with MPRester(MP_API_KEY) as mpr:
            structure = mpr.get_structure_by_material_id(material_id)
            if not structure:
                return f"ERROR_NO_DATA: No structure found for '{material_id}'."
            
            sga = SpacegroupAnalyzer(structure)
            crystal_system = sga.get_crystal_system()
            sg_symbol = sga.get_space_group_symbol()
            
            lattice = structure.lattice
            a, b, c = lattice.a, lattice.b, lattice.c
            alpha, beta, gamma = lattice.alpha, lattice.beta, lattice.gamma
            
            # Check if centrosymmetric (contains inversion center)
            is_centro = any(np.allclose(op.rotation_matrix, -np.eye(3)) for op in sga.get_symmetry_operations())
            
            result_str = f"Structure Data for {material_id}:\n"
            result_str += f" - Crystal System: {crystal_system}\n"
            result_str += f" - Space Group Symbol: {sg_symbol}\n"
            result_str += f" - Centrosymmetric: {is_centro}\n"
            result_str += f" - Lattice Constants: a={a:.3f} Å, b={b:.3f} Å, c={c:.3f} Å\n"
            result_str += f" - Lattice Angles: alpha={alpha:.2f}°, beta={beta:.2f}°, gamma={gamma:.2f}°\n"
            
            return result_str
            
    except Exception as e:
        return f"ERROR_CONNECTION: API Error fetching structure for {material_id}: {str(e)}"
