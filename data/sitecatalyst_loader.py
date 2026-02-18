import pandas as pd
from .base_loader import BaseLoader


class SiteCatalystLoader(BaseLoader):

    def load(self):
        return pd.read_csv(self.file_path)

    def normalize(self, df: pd.DataFrame):
        # Defaults for missing columns in this raw slice
        df["dropped"] = False
        df["device"] = "Unknown"
        df["timestamp"] = 0

        df = df.rename(columns={
            "Session_ID": "session_id",
            "pagename": "page"
        })

        return df[["session_id", "page", "device", "timestamp", "dropped"]]
