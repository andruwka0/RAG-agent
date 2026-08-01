from dataclasses import dataclass, field
import tiktoken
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

@dataclass
class Section:
    header: str | None
    text : str
    page_numbers: list[int] = field(default_factory=list)

class ChunkingEngine:
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 64):
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

    def chunk_document(self, document: ParsedDocument) -> list[Chunk]:
        """Разбивает документ на chunks."""
        pass

    def _split_by_headers(self, pages: list[ParsedPage]) -> list[Section]:
        """Разбивает по заголовкам."""
        sections = []
        current_header = None
        current_text = ""
        current_pages = []
        for page in pages:
            remaining_text = page.text

            for header in page.headers:
                parts = remaining_text.split(header, 1)
                if len(parts) == 2:
                    text_before = parts[0]
                    text_after = parts[1]

                    current_text += "\n" + text_before.strip()
                    if page.page_number not in current_pages:
                        current_pages.append(page.page_number)
                    if current_text.strip() or current_header:
                        sections.append(Section(current_header, current_text, current_pages.copy()))

                    current_header = header
                    current_text = ""
                    current_pages = [page.page_number]

                    remaining_text = text_after
                else:
                    pass

            current_text += "\n" + remaining_text.strip()
            if page.page_number not in current_pages:
                current_pages.append(page.page_number)

        if current_text.strip() or current_header:
            sections.append(Section(current_header, current_text.strip(), current_pages.copy()))

        return sections

    def _split_recursive(self, text: str, page_numbers: list[int]) -> list[Chunk]:
        """Рекурсивное разбиение длинных секций."""
        pass

    def _count_tokens(self, text: str) -> int:
        """Подсчёт токенов (tiktoken или len(text.split()))."""
        pass