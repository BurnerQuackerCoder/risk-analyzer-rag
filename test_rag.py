from app.services.llm_service import answer_query; question = "What is this document about?"; print(f"\nQuestion: {question}\n"); answer = answer_query(question); print(f"Answer:\n{answer}\n")
