import fitz

from src.app.errors import AppError


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    if not pdf_bytes:
        raise AppError(
            code="EMPTY_FILE",
            message="PDF 文件不能为空",
            retryable=False,
        )

    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception:
        raise AppError(
            code="INVALID_PDF",
            message="无法读取 PDF 文件，请确认上传的是合法 PDF",
            retryable=False,
        )

    texts: list[str] = []

    try:
        for page_index, page in enumerate(doc):
            page_text = page.get_text("text", sort=True).strip()

            if page_text:
                texts.append(f"\n\n--- Page {page_index + 1} ---\n{page_text}")

    finally:
        doc.close()

    full_text = "\n".join(texts).strip()

    if not full_text:
        raise AppError(
            code="PDF_TEXT_EMPTY",
            message="没有从 PDF 中提取到文本。这个 PDF 可能是扫描版，需要 OCR。",
            retryable=False,
        )

    return full_text