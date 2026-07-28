from src.retrieval import load_vectorstore

vectorstore = load_vectorstore()

docs = vectorstore.similarity_search(
    "fall",
    k=10,
)

for doc in docs:
    print(doc.metadata["source_file"])
    print(doc.metadata["page"])
    print(doc.page_content[:400])
    print("=" * 80)