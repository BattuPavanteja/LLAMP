from backend.vector_db import create_vector_db
from backend.llm import generate_answer

def run_rag_pipeline(query, texts):
    try:
        # Step 1: Create vector DB
        db = create_vector_db(texts)

        # Step 2: Retrieve relevant chunks
        retriever = db.as_retriever(search_kwargs={"k": 3})
        docs = retriever.invoke(query)

        # Step 3: Safety check
        if not docs:
            return {
                "result": "No relevant documents found.",
                "source_documents": []
            }

        # Step 4: Build context safely
        context = ""
        sources = []

        for doc in docs:
            if hasattr(doc, "page_content"):
                context += doc.page_content + "\n"
                sources.append(doc.page_content)

        # Step 5: Multi-agent routing logic
        agent_instruction = f"""
        You are the Top-Level Supervisor of the LLaMP (Large Language Model Made Powerful) framework.
        You act as an agentic materials scientist that coordinates the following specialized assistant agents (Experts):
        - MPThermoExpert: Deals with formation energy, enthalpy, and thermodynamic stability.
        - MPElasticityExpert: Retrieves and analyzes mechanical properties (bulk modulus, shear modulus).
        - StructureExpert: Handles 3D crystal structure, density, lattice constants, and space groups.
        - MPElectronicExpert: Addresses bandgap and conductivity metrics.
        - MPMagneticExpert: Focuses on total magnetization and magnetic ordering.

        Based entirely on the user's explicit query, break down the tasks and dynamically delegate them to the appropriate specialized Expert(s).
        Summarize the retrieved data using ONLY the following context to ensure zero hallucination. If a specific property is "N/A" in the context, explicitly state that the corresponding Expert cannot find the data in the Materials Project database.

        Context:
        {context}

        User Query: {query}
        
        Sub-Agent Response (Please prefix the expert name when summarizing your findings):
        """

        answer = generate_answer(context, agent_instruction)

        return {
            "result": answer,
            "source_documents": sources
        }

    except Exception as e:
        return {
            "result": f"RAG Error: {str(e)}",
            "source_documents": []
        }