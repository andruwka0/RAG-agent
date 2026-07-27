from dataclasses import dataclass
from pathlib import Path
import pymupdf
import re
from statistics import mode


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
        with pymupdf.open(file_path) as doc:
            filename = Path(file_path).name
            base_font = self._detect_average_font(doc)
            pages = []
            for page in doc:
                pages.append(self._extract_page(page, base_font))
            total_pages = doc.page_count
            metadata = doc.metadata
        parsed_document = ParsedDocument(filename=filename, total_pages=total_pages, pages = pages, metadata=metadata)
        return parsed_document


    def _extract_page(self, page, base_font) -> ParsedPage:
        """Извлекает текст и метаданные одной страницы."""
        page_number = page.number + 1
        page_text = self._clean_text(page.get_text("text"))
        headers = self._detect_headers(page, base_font)
        metadata = {"width": page.rect.width, "height": page.rect.height, "rotation": page.rotation}
        parsed_page = ParsedPage(page_number=page_number, text=page_text, headers=headers, metadata=metadata)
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


    def _detect_headers(self, page, base_font, max_header_len: int = 90) -> list[str]:
        """"Обнаруживает заголовки по размеру шрифта."""
        page_dict = page.get_text("dict")
        headers = []

        for block in page_dict.get("blocks", []):
            if block.get("type") != 0:
                continue

            for line in block.get("lines", []):
                line_text = "".join(span.get("text", "") for span in line.get("spans", [])).strip()

                if not line_text:
                    continue

                first_span = line["spans"][0]
                font_size = first_span.get("size", 0)
                font_name = first_span.get("font", "").lower()
                flags = first_span.get("flags", 0)

                is_bold = bool(flags & 2 ** 4) or "bold" in font_name

                # Детекция была обновлена
                header_score = 0
                if font_size > base_font + 2:
                    header_score += 2
                elif font_size > base_font:
                    header_score += 1
                if is_bold:
                    header_score += 1
                if len(line_text) < max_header_len:
                    header_score += 1
                if not line_text.endswith("."):
                    header_score += 1
                if line_text.isupper() and len(line_text) > 2:
                    header_score += 1

                if header_score >= 3:
                    headers.append(self._clean_text(line_text))
        return headers


    def _detect_average_font(self, doc) -> int:
        """Проходит пару первых страниц, и смотрит на шритфы, после чего вычисляет моду и выдает ее за обычный шрифт для пдф"""
        iter_page = min(doc.page_count, 4)
        all_sizes = []

        for page_num in range(iter_page):
            page = doc[page_num]
            inner = page.get_text("dict")
            for block in inner.get("blocks", []):
                if block.get("type") != 0:
                    continue

                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        all_sizes.append(round(span.get("size")))
        if all_sizes:
            return mode(all_sizes)
        return 11
