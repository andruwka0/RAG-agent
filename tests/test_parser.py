import pytest
from unittest.mock import MagicMock
from parsers.pdf_parser import PDFParser, ParsedPage  # Замени your_module на имя твоего файла


@pytest.fixture
def parser():
    """Фикстура для создания экземпляра парсера перед каждым тестом."""
    return PDFParser()


# ==========================================
# 1. Тестирование чистых функций (_clean_text)
# ==========================================
def test_clean_text_removes_null_bytes(parser):
    text = "Hello\x00 World"
    assert parser._clean_text(text) == "Hello World"


def test_clean_text_normalizes_quotes_and_dashes(parser):
    text = "Он сказал «Привет» — и ушел"
    assert parser._clean_text(text) == 'Он сказал "Привет" - и ушел'


def test_clean_text_fixes_hyphenation(parser):
    text = "Это длинное предло-\nжение."
    assert parser._clean_text(text) == "Это длинное предложение."


def test_clean_text_cleans_lists_and_spaces(parser):
    text = " Первый пункт    \n\n\nВторой пункт"
    assert parser._clean_text(text) == "- Первый пункт \n\nВторой пункт"


# ==========================================
# 2. Тестирование детекции заголовков (_detect_headers)
# ==========================================
def test_detect_headers(parser):
    """Тестируем логику определения заголовков через мок (подмену) словаря PyMuPDF."""

    # Создаем фейковую страницу PDF
    mock_page = MagicMock()

    # Эмулируем структуру, которую возвращает page.get_text("dict")
    mock_dict = {
        "blocks": [
            {
                "type": 0,  # Текстовый блок
                "lines": [
                    # Строка 1: Крупный жирный шрифт (Должен быть заголовком)
                    {
                        "spans": [{"text": "1. Введение", "size": 14.0, "font": "Arial-Bold", "flags": 16}]
                    },
                    # Строка 2: Обычный текст (НЕ заголовок, размер 10)
                    {
                        "spans": [{"text": "Это обычный текст абзаца.", "size": 10.0, "font": "Arial", "flags": 0}]
                    },
                    # Строка 3: Длинная строка, оканчивается точкой (НЕ заголовок, хоть и жирный)
                    {
                        "spans": [{"text": "Это жирное предложение, но оно заканчивается точкой.", "size": 12.0,
                                   "font": "Arial-Bold", "flags": 16}]
                    }
                ]
            }
        ]
    }

    # Настраиваем мок так, чтобы при вызове get_text("dict") возвращался наш словарь
    mock_page.get_text.return_value = mock_dict

    # Вызываем нашу функцию
    headers = parser._detect_headers(mock_page, min_font_size=12.0)

    # Проверяем результаты
    assert len(headers) == 1
    assert headers[0] == "1. Введение"