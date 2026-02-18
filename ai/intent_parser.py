import re


class IntentParser:

    def parse(self, query: str):

        intent = None
        page = None
        device = None

        if "drop" in query.lower():
            intent = "root_cause"

        # Mapping keywords to exact page names in data source
        page_mapping = {
            "address": "Address Entry",
            "entry": "Address Entry",
            "plan": "Plans",
            "accessory": "Accessories",
            "accessories": "Accessories",
            "contact": "Contact Info",
            "info": "Contact Info",
            "credit": "Credit Check",
            "shipping": "Shipping",
            "review": "Order Review",
            "order": "Order Review",
            "confirm": "Order Confirmation",
            "confirmation": "Order Confirmation"
        }

        for keyword, full_name in page_mapping.items():
            if keyword in query.lower():
                page = full_name
                break

        if "mobile" in query.lower():
            device = "Mobile"
        elif "desktop" in query.lower():
            device = "Desktop"

        return {
            "intent": intent,
            "page": page,
            "device": device
        }
