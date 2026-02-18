import pandas as pd
from .base_loader import BaseLoader


class QualtricsLoader(BaseLoader):

    def load(self):
        return pd.read_csv(self.file_path)

    def normalize(self, df: pd.DataFrame):
        # Placeholders for unified schema
        df["page"] = "Unknown"
        df["device"] = "Unknown"
        df["timestamp"] = 0
        df["dropped"] = False

        df = df.rename(columns={
            "Sessionid": "session_id",
            "Feedback_Input": "feedback"
        })

        return df[["session_id", "page", "device", "timestamp", "dropped", "feedback"]]
