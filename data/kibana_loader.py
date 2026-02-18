import pandas as pd
from .base_loader import BaseLoader


class KibanaLoader(BaseLoader):

    def load(self):
        return pd.read_csv(self.file_path)

    def normalize(self, df: pd.DataFrame):
        # Infer dropped status: status_code >= 400 or Error Message exists
        df["dropped"] = (df["status_code"] >= 400) | (df["Error Message"].fillna("").str.len() > 0)

        # Infer device from useragent
        df["device"] = df["useragent"].apply(lambda x: "Mobile" if "Android" in str(x) or "iPhone" in str(x) else "Desktop")

        df = df.rename(columns={
            "pagename": "page",
            "session_id": "session_id"
        })

        return df[["session_id", "page", "device", "timestamp", "dropped"]]
