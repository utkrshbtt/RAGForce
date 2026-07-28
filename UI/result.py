from dataclasses import dataclass


@dataclass
class DocumentManagerResult:
    """
    Result returned by the document manager.
    """

    processed: bool = False
    deleted: bool = False