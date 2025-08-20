import asyncio
from agot import AGOT
from llm import LLM
from pydantic import BaseModel
from typing import List
from pydantic import BaseModel, Field

# Define a simple schema for the answer
class QA(BaseModel):
    explanation: str = Field(..., description="Explanation for the answer")
    answer: str = Field(
        ...,
        description="Final answer (only give A/B/C/D/Uncertain) without any additional explanation.",
    )

async def main():
    # Initialize the LLM (using a smaller model for testing)
    llm = LLM("Qwen/Qwen2.5-7B")  # Using a smaller model for faster testing
    
    # Initialize AGOT framework
    agot = AGOT(
        llm=llm,
        max_new_tasks=2,
        max_depth=1,
        verbose=2,
        max_num_layers=2,
        max_concurrent_tasks=10,
        layer_depth_reduction=True,
    )
    
    # Simple test question
    question = """
Question: Compounds that have the same molecular formula but are different in their structural arrangement are known as isomers. Isomers have two types, constitutional isomers and stereoisomers. Constitutional isomers have the same molecular formula but differ in their structures. In stereoisomers, molecules are connected in the same way, but their arrangements in space are different.
Among the given compounds (benzoquinone & cyclohexane-1,3,5-trione) the compound that does not show tautomerism (A) and among methyl 2-hydroxypropanoate and dimethyl fumarate which one will show optical isomerism (B).

Options:
A. A = benzoquinone, B = methyl 2-hydroxypropanoate
B. A = cyclohexane-1,3,5-trione, B = methyl 2-hydroxypropanoate
C. A = benzoquinone, B = dimethyl fumarate
D. A = cyclohexane-1,3,5-trione, B = dimethyl fumarate

Answer (A/B/C/D)
"""
    
    # Run the AGOT framework
    print("Running AGOT framework...")
    result = await agot.run_async(question, QA)
    
    # Print results
    print("\n" + "="*50)
    print("FINAL RESULT:")
    print("="*50)
    print(f"Question: {question}")
    print(f"Final Answer: {result.final_answer.answer}")
    print(f"Explanation: {result.final_answer.explanation}")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(main())