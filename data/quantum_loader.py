import pandas as pd
from .base_loader import BaseLoader


class QuantumMetricLoader(BaseLoader):

    def load(self):
        return pd.read_csv(self.file_path)

    def normalize(self, df: pd.DataFrame):
        # Infer dropped status: friction_score > 70 or any rage_click
        df["dropped"] = (df["friction_score"] > 70) | (df["rage_click"] > 0)
        
        # Defaults for missing columns
        df["device"] = "Unknown"
        df["timestamp"] = 0

        df = df.rename(columns={
            "sessionid": "session_id",
            "pagename": "page"
        })

        return df[["session_id", "page", "device", "timestamp", "dropped"]]
