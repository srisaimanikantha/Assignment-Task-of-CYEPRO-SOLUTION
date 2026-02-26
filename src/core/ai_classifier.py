import difflib

class AIClassifier:
    """
    In production, this would use an optimized ONNX sentence-transformer model
    or a call to an LLM for priority extraction.
    For this demo, we mock it using basic string similarity to keep dependencies light.
    """
    
    @staticmethod
    def is_semantic_duplicate(new_message: str, recent_messages: list[str], threshold: float = 0.85) -> bool:
        if not recent_messages:
            return False
            
        for old_msg in recent_messages:
            ratio = difflib.SequenceMatcher(None, new_message.lower(), old_msg.lower()).ratio()
            if ratio >= threshold:
                return True
        return False
        
    @staticmethod
    def predict_urgency(message: str) -> str:
        """Simple mock identifying urgency based on keywords."""
        m = message.lower()
        if any(w in m for w in ["fraud", "suspicious", "fail", "decline", "urgent"]):
            return "HIGH"
        if any(w in m for w in ["sale", "promo", "newsletter", "update"]):
            return "LOW"
        return "NORMAL"

classifier = AIClassifier()
