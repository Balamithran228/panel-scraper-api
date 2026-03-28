from abc import ABC, abstractmethod


class BaseParser(ABC):

    @abstractmethod
    async def get_pages(self, url: str):
        pass
