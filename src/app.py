
from __future__ import annotations
import sys
import time
from src.utils import format_sources
from src.chatbot import build_chain
from src.config import (APP_NAME ,VERSION)



def print_banner() -> None:
    print("\n" + "=" * 60)
    print("    RAG PDF Assistant  (powered by LangChain + Groq + Ollama)")
    print("=" * 60)
    print("  Ask anything about your PDF document.")
    print("  sources  → Toggle source display")
    print("  quit     → Exit application")
    print("=" * 60 + "\n")






def main() -> None:
    print_banner()

    try:
        chain = build_chain()
    except FileNotFoundError as e:
        print(f"\n  Error: {e}")
        sys.exit(1)
    except EnvironmentError as e:
        print(f"\n  Config error: {e}")
        sys.exit(1)

    show_sources = False   
    last_result  = None    

    while True:
        try:
            user_input = input("  You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n  Goodbye!")
            break

        
        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "q"):
            print("\n  Goodbye!")
            break

        if user_input.lower() == "sources":
            
            show_sources = not show_sources
            
            print(
                f"\nSource display: "
                f"{'ON' if show_sources else 'OFF'}"
            )

            if (
                show_sources
                and last_result
            ):

                print(
                    format_sources(
                        last_result.get(
                            "source_documents",
                            []
                        )
                    )
                )

            print()

            continue

        try:

            print(
                "\nAssistant: ",
                end="",
                flush=True,
            )

            start_time = time.time()

            result = chain.invoke(
                {
                    "query": user_input
                }
            )

            elapsed = (
                time.time()
                - start_time
            )

            last_result = result

            answer = result.get(
                "result",
                ""
            )

            if not answer.strip():

                answer = (
                    "No answer returned."
                )

            print(answer)

            print(
                f"\nRetrieved in "
                f"{elapsed:.2f}s"
            )

            if show_sources:

                print(
                    format_sources(
                        result.get(
                            "source_documents",
                            []
                        )
                    )
                )

        except Exception as error:

            print(
                f"\nError: {error}"
            )

            print(
                "\nTroubleshooting:"
            )

            print(
                "- Ensure Ollama is running"
            )

            print(
                "- Ensure vectorstore exists"
            )

            print(
                "- Check GROQ_API_KEY"
            )

        print()


if __name__ == "__main__":
    main()
