"""
Safety Governor
Non-bypassable safety layer that ensures safe decisions
Always errs on the side of caution
"""

from typing import Dict, Optional
from place.place_engine import Place


class SafetyGovernor:
    """Enforces safety constraints on all decisions"""
    
    @staticmethod
    def enforce(decision: Optional[Dict], place: Place, 
                actions: list) -> Dict:
        """
        Enforce safety constraints on decision
        
        Args:
            decision: Decision from rule engine (may be None)
            place: Current place context
            actions: List of detected actions
        
        Returns:
            Safe decision (never None, always safe)
        """
        # If no decision made, default to safe monitoring
        if decision is None:
            return SafetyGovernor._get_safe_default(actions)
        
        # If decision exists, validate it's safe
        validated = SafetyGovernor._validate_decision(decision, place, actions)
        
        return validated
    
    @staticmethod
    def _validate_decision(decision: Dict, place: Place, actions: list) -> Dict:
        """
        Validate and potentially escalate decision for safety
        
        Returns:
            Validated (possibly escalated) decision
        """
        priority = decision.get("priority", 999)
        
        # If remote area and any critical actions, escalate
        if place.place_type.value == "REMOTE" and priority > 1:
            critical_actions = ["TACHYCARDIA", "HRV_COLLAPSE", "OXYGEN_DROP"]
            if any(action in actions for action in critical_actions):
                # Escalate to emergency
                decision = decision.copy()
                decision["priority"] = 1
                decision["decision"] = "REMOTE_EMERGENCY_ESCALATED"
                decision["response"] = [
                    "ALERT_USER_CRITICAL",
                    "CALL_EMERGENCY_IMMEDIATE",
                    "SHARE_LOCATION_DATA"
                ]
        
        # If multiple critical actions but decision is moderate, escalate
        critical_count = sum(1 for a in actions 
                           if a in ["TACHYCARDIA", "HRV_COLLAPSE", "SEVERE_OXYGEN_DROP", 
                                   "ECG_ABNORMALITY"])
        if critical_count >= 2 and priority > 1:
            decision = decision.copy()
            decision["priority"] = 1
            decision["decision"] = decision.get("decision", "UNKNOWN") + "_ESCALATED"
            if "CALL_EMERGENCY_IMMEDIATE" not in decision.get("response", []):
                decision["response"] = ["CALL_EMERGENCY_IMMEDIATE"] + decision.get("response", [])
        
        return decision
    
    @staticmethod
    def _get_safe_default(actions: list) -> Dict:
        """
        Get safe default decision when no rules match
        
        Returns:
            Safe default decision
        """
        # If any actions detected but no rule matched, recommend monitoring
        if actions:
            return {
                "id": "SAFE_DEFAULT",
                "priority": 4,
                "name": "Safe Monitoring",
                "decision": "MONITOR_CONTINUOUSLY",
                "response": [
                    "CONTINUE_MONITORING",
                    "ADVISE_REST",
                    "REASSESS_IN_15_MINUTES"
                ],
                "explanation": "No specific rule matched, but actions detected - monitoring recommended"
            }
        
        # No actions, all normal
        return {
            "id": "NORMAL_STATE",
            "priority": 4,
            "name": "Normal State",
            "decision": "NORMAL_MONITORING",
            "response": [
                "CONTINUE_MONITORING",
                "LOG_DATA"
            ],
            "explanation": "All systems normal"
        }
    
    @staticmethod
    def requires_emergency_call(decision: Dict) -> bool:
        """Check if decision requires emergency call"""
        response = decision.get("response", [])
        return "CALL_EMERGENCY_IMMEDIATE" in response
    
    @staticmethod
    def is_critical(decision: Dict) -> bool:
        """Check if decision is critical"""
        return decision.get("priority", 999) == 1

