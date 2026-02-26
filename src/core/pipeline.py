import time
import uuid
from src.models import Event, Decision, DecisionType, PriorityHint
from src.core.state import state
from src.core.ai_classifier import classifier

def evaluate_event(event: Event) -> Decision:
    start_time = time.perf_counter()
    event_id = str(uuid.uuid4())
    
    try:
        # 1. Check TTL (Load shedding)
        if int(time.time()) > event.expires_at:
            return _make_decision(event_id, start_time, DecisionType.NEVER, "EXPIRED", "Event TTL exceeded")

        # 2. Exact Deduplication
        if not state.set_dedupe_key(event.user_id, event.dedupe_key):
            return _make_decision(event_id, start_time, DecisionType.NEVER, "EXACT_DUPLICATE")

        # 3. Handle Auto Priority
        priority = event.priority_hint
        if priority == PriorityHint.AUTO:
            priority = PriorityHint(classifier.predict_urgency(event.message))

        # 4. Near-Duplicate Check (AI Semantic Matching)
        recent_msgs = state.get_recent_messages(event.user_id)
        if classifier.is_semantic_duplicate(event.message, recent_msgs):
            return _make_decision(event_id, start_time, DecisionType.NEVER, "SEMANTIC_DUPLICATE", "Highly similar to recent alert")

        # 5. Alert Fatigue Guard
        if state.is_fatigued(event.user_id, event.channel.value):
            if priority in [PriorityHint.CRITICAL, PriorityHint.HIGH]:
                # Escalate through fatigue limit
                _record_success_state(event.user_id, event.channel.value, event.message)
                return _make_decision(event_id, start_time, DecisionType.NOW, "CLEARED_URGENT_OVERRIDE", f"Fatigued but priority was {priority.value}")
            else:
                return _make_decision(event_id, start_time, DecisionType.LATER, "FATIGUE_LIMIT_REACHED", "Scheduled for digest")

        # 6. Final Clearance
        _record_success_state(event.user_id, event.channel.value, event.message)
        return _make_decision(event_id, start_time, DecisionType.NOW, "CLEARED")

    except Exception as e:
        # Fallback mechanism: fail open
        return _make_decision(event_id, start_time, DecisionType.NOW, "FALLBACK_ERROR", f"Error during eval: {str(e)}")

def _record_success_state(user_id: str, channel: str, message: str):
    state.increment_fatigue(user_id, channel)
    state.add_message_to_history(user_id, message)

def _make_decision(event_id: str, start_time: float, decision: DecisionType, reason: str, detail: str = None) -> Decision:
    latency = (time.perf_counter() - start_time) * 1000
    return Decision(
        event_id=event_id,
        decision=decision,
        reason_code=reason,
        latency_ms=round(latency, 2),
        detail=detail
    )
