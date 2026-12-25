import re
import unicodedata


class TextCleaner:
    """Normalize extracted scientific text."""

    @staticmethod
    def clean(text: str) -> str:
        text = unicodedata.normalize("NFC", text)

        text = text.replace("\u00ad", "")
        text = text.replace("\u00a0", " ")

        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        text = re.sub(r"[ \t]+", " ", text)

        text = "\n".join(line.strip() for line in text.splitlines())

        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()
