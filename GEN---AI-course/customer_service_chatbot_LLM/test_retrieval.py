from src.langchain_helper import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = FAISS.load_local(
    "storage/faiss_index",
    embeddings
)

question = "What courses are available?"

results = db.similarity_search(question, k=5)

print("\nRETRIEVED DOCUMENTS:\n")

for i, doc in enumerate(results, 1):
    print(f"\nDOCUMENT {i}")
    print(doc.page_content)
    print("-" * 50)