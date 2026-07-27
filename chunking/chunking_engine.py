from dataclasses import dataclass

from pdf_parser import ParsedDocument, ParsedPage


@dataclass
class Chunk:
    chunk_id: str                  # уникальный ID (uuid)
    document_id: str               # ID документа
    text: str                      # текст фрагмента
    page_numbers: list[int]        # страницы, к которым относится chunk
    chunk_index: int               # порядковый номер в документе
    headers_hierarchy: list[str]   # цепочка заголовков ["Глава 3", "Статья 15"]
    token_count: int               # количество токенов
    metadata: dict                 # дополнительные метаданные


class ChunkingEngine:
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 64):
        pass

    def chunk_document(self, document: ParsedDocument) -> list[Chunk]:
        """Разбивает документ на chunks."""
        pass

    def _split_by_headers(self, pages: list[ParsedPage]) -> list[str]:
        """Разбивает по заголовкам."""
        pass

    def _split_recursive(self, text: str, page_numbers: list[int]) -> list[Chunk]:
        """Рекурсивное разбиение длинных секций."""
        pass

    def _count_tokens(self, text: str) -> int:
        """Подсчёт токенов (tiktoken или len(text.split()))."""
        pass