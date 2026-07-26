from dataclasses import dataclass
from pathlib import Path
import pymupdf
import re


@dataclass
class ParsedPage:
    page_number: int         # номер страницы (1-based)
    text: str                # полный текст страницы
    headers: list[str]       # обнаруженные заголовки
    metadata: dict           # любые метаданные

@dataclass
class ParsedDocument:
    filename: str
    total_pages: int
    pages: list[ParsedPage]
    metadata: dict           # автор, название, дата создания


class PDFParser:
    def parse(self, file_path: str) -> ParsedDocument:
        """Парсит PDF и возвращает структурированный документ."""
        doc = pymupdf.open(file_path)
        filename = Path(file_path).name
        pages = []
        for page in doc:
            pages.append(self._extract_page(page))
        total_pages = doc.page_count
        metadata = doc.metadata
        pared_document = ParsedDocument(filename=filename, total_pages=total_pages, pages = pages, metadata=metadata)
        return pared_document


    def _extract_page(self, page) -> ParsedPage:
        """Извлекает текст и метаданные одной страницы."""
        page_number = page.number + 1
        page_text = page.get_text("text")
        metadata = {"width": page.rect.width, "height": page.rect.height, "rotation": page.rotation}
        parsed_page = ParsedPage(page_number=page_number, text=page_text, metadata=metadata)
        return parsed_page


    def _clean_text(self, text: str) -> str:
        """Очищает текст: нормализация пробелов, удаление мусора."""
        text = text.replace("\x00", "")
        text = text.replace("\xa0", " ")
        text = text.replace("\x0c", "\n")
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        text = re.sub(r"[«»“”‘’]", '"', text)  # Все кавычки в стандартные
        text = re.sub(r"[—–−]", "-", text)

        text = re.sub(r"[\uF0B7]", "-", text)


        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"(\w+)-\n(\w+)", r"\1\2", text)

        text = text.strip()
        return text



    def _detect_headers(self, page) -> list[str]:
        """Обнаруживает заголовки по размеру шрифта."""
