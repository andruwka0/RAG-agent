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
        headers = self._detect_headers(page)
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

    def _detect_headers(self, page, min_font_size: float = 12.5, max_header_len: int = 120) -> list[str]:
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

                # Детекция:
                # 1. Шрифт крупнее обычного ИЛИ шрифт нормального размера, но жирный
                # 2. Длина строки разумная для заголовка
                # 3. Не заканчивается точкой (типичное свойство заголовков)
                is_header_style = (font_size >= min_font_size) or is_bold
                is_valid_length = len(line_text) <= max_header_len
                does_not_end_with_dot = not line_text.endswith(".")

                if is_header_style and is_valid_length and does_not_end_with_dot:
                    cleaned_header = self._clean_text(line_text)
                    if cleaned_header:
                        headers.append(cleaned_header)
        return headers


"""тут нужно переделать логику с пониманием заголовка, сделать не 3 из 3, а 2 из 3 например или вывести 
какой-то еще призрак, например bold что кстати уже есть хи хи хи ха

также хочу сам разобраться, почему и как работает"""

