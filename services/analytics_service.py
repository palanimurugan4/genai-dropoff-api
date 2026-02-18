from ai.ai_agent import ai_analytics
import pandas as pd

class AnalyticsService:

    def __init__(self, repository):
        self.repository = repository

    async def handle_request(self, parsed_dict):
        df = self.repository.get_sessions(
            page=parsed_dict.get("page"),
            device=parsed_dict.get("device")
        )

        intent = parsed_dict.get("intent")
        page = parsed_dict.get("page")

        # If we have a page, we should at least show the stats (summary/root_cause)
        if page and (intent in ["root_cause", "summary"] or intent is None):
            return await self._root_cause(df, page)

        return {"message": "Intent not supported yet. Please ask about drop-offs or summaries for specific pages."}

    async def _root_cause(self, df, page_name):

        if df.empty:
            return {"message": "No data found"}

        total_sessions = len(df)
        drop_rate = round(df["dropped"].mean() * 100, 2)

        # Calculate breakdown by device
        device_breakdown = (
            df.groupby("device")["dropped"]
            .mean()
            .mul(100)
            .round(2)
            .to_dict()
        )

        stats = {
            "page": page_name or (df["page"].iloc[0] if "page" in df.columns else None),
            "total_sessions": total_sessions,
            "drop_rate": drop_rate,
            "device_drop_rate": device_breakdown
        }

        # Create a summary for the AI
        summary_lines = []
        if "Latency_ms" in df.columns:
            avg_latency = df["Latency_ms"].mean()
            summary_lines.append(f"Average Latency: {round(avg_latency, 2)}ms")
        
        if "Error Message" in df.columns:
            errors = df["Error Message"].dropna().value_counts().head(3).to_dict()
            summary_lines.append(f"Top 3 Errors: {errors}")

        if "friction_score" in df.columns:
            avg_friction = df["friction_score"].mean()
            summary_lines.append(f"Average Friction Score: {round(avg_friction, 2)}")

        data_summary = "\n".join(summary_lines) or "No detailed technical/friction logs available for this segment."

        # Call AI for analysis
        try:
            ai_insight = await ai_analytics.analyze_drop_off(page_name, stats, data_summary)
            stats["ai_analysis"] = ai_insight
        except Exception as e:
            stats["ai_analysis"] = f"AI Analysis currently unavailable: {str(e)}"

        return stats
