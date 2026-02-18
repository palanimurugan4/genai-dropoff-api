from abc import ABC, abstractmethod
import pandas as pd


class BaseLoader(ABC):

    def __init__(self, file_path: str):
        self.file_path = file_path

    @abstractmethod
    def load(self) -> pd.DataFrame:
        pass

    @abstractmethod
    def normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        pass

    def load_and_normalize(self) -> pd.DataFrame:
        df = self.load()
        return self.normalize(df)
