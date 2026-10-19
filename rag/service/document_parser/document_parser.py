from abc import ABC, abstractmethod
from unittest import case

import magic
from ninja import UploadedFile

__CHUNK_SIZE = 256

class DocumentParserStrategy(ABC):
    @abstractmethod
    async def parse_document(self, document: UploadedFile) -> str:
        pass


class TextDocumentParserStrategy(DocumentParserStrategy):
    async def parse_document(self, document: UploadedFile) -> str:
        content = (document.read()
                   .decode('utf-8')
                   )
        return content

class DocumentParserStrategyFactory:
    __SIG_BYTES = 1024
    @staticmethod
    def create_strategy(document: UploadedFile) -> tuple[str, DocumentParserStrategy]:
        sig_buff = document.read(DocumentParserStrategyFactory.__SIG_BYTES)
        document.seek(0)

        mime = magic.from_buffer(sig_buff, mime=True)

        match mime:
            case 'text/plain':
                return mime, TextDocumentParserStrategy()
            case _:
                raise NotImplementedError()

