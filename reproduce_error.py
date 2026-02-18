import asyncio
import os
from ai.ai_agent import ai_analytics
from config.settings import settings

async def main():
    query = "why are mobile users dropping on Payment?"
    print(f"Testing query: {query}")
    try:
        parsed = await ai_analytics.extract_intent(query)
        print(f"Parsed: {parsed}")
        
        # Mocking the rest of the flow
        stats = {"total_sessions": 100, "drop_rate": 15.0}
        data_summary = "Avg Latency: 200ms"
        
        print("Calling analyze_drop_off...")
        insight = await ai_analytics.analyze_drop_off(parsed.page, stats, data_summary)
        print(f"AI Insight: {insight}")
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
