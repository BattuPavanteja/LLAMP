def format_material(doc):
    # Safely handle the symmetry object 
    symmetry = getattr(doc, 'symmetry', None)
    crystal_system = symmetry.crystal_system.name if symmetry and hasattr(symmetry, 'crystal_system') else 'N/A'
    space_group = symmetry.symbol if symmetry and hasattr(symmetry, 'symbol') else 'N/A'
    
    return f"""
Material: {doc.formula_pretty}
--- MPElectronicExpert (Electronic) ---
Band Gap: {getattr(doc, 'band_gap', 'N/A')} eV
--- MPMagneticExpert (Magnetic) ---
Magnetic Ordering: {getattr(doc, 'ordering', 'N/A')}
Total Magnetization: {getattr(doc, 'total_magnetization', 'N/A')} µB/f.u.
--- MPElasticityExpert (Mechanical) ---
Bulk Modulus: {getattr(doc, 'bulk_modulus', 'N/A')} GPa
Shear Modulus: {getattr(doc, 'shear_modulus', 'N/A')} GPa
--- MPThermoExpert (Thermodynamics) ---
Formation Energy: {getattr(doc, 'formation_energy_per_atom', 'N/A')} eV/atom
Energy Above Hull: {getattr(doc, 'energy_above_hull', 'N/A')} eV/atom
--- StructureExpert (Structure) ---
Density: {getattr(doc, 'density', 'N/A')} g/cm³
Crystal System: {crystal_system}
Space Group: {space_group}
"""