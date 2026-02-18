import pandas as pd


class UnifiedSessionRepository:

    def __init__(self, loaders: list):
        self.loaders = loaders
        self._data = None

    def load_all(self):

        if self._data is None:
            frames = [loader.load_and_normalize() for loader in self.loaders]
            self._data = pd.concat(frames, ignore_index=True)

        return self._data

    def get_sessions(self, page=None, device=None):

        df = self.load_all()

        if page:
            df = df[df["page"] == page]

        if device:
            df = df[df["device"] == device]

        return df
