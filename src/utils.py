from langchain_core.documents import Document
import unicodedata
def format_sources( docs: list[Document]) -> str:
    
    if not docs:
        return "No sources found."
    
    sources = set()
      
    for doc in docs:

        source = (doc.metadata.get("source_file","Unknown File") )

        page = (doc.metadata.get("page",0) + 1)

        

    sources.add(f"• {source} (Page {page})") 
     
    return "\n".join(sorted(sources))



def clean_text(
    text: str
) -> str:

    text = unicodedata.normalize(
        "NFKC",
        text
    )

    text = (
        text
        .encode(
            "utf-8",
            errors="ignore"
        )
        .decode("utf-8")
    )

    return text.replace(
        "\x00",
        ""
    )