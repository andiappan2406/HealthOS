"""
Explainability Layer
Provides clear explanations for every decision made
No black box - every decision is explainable
"""

from typing import Dict, List
from context.context_engine import Context
from place.place_engine import Place


class Explainability:
    """Generates human-readable explanations for decisions"""
    
    @staticmethod
    def explain(decision: Dict, context: Context, actions: List[str], 
                place: Place, sensor_state: Dict = None) -> Dict:
        """
        Generate complete explanation for a decision
        
        Args:
            decision: The decision made
            context: User context
            actions: Actions that triggered the decision
            place: Current place
            sensor_state: Current sensor readings
        
        Returns:
            Complete explanation dictionary
        """
        explanation = {
            "decision_id": decision.get("id", "UNKNOWN"),
            "decision_name": decision.get("name", "Unknown Decision"),
            "decision_type": decision.get("decision", "UNKNOWN"),
            "priority": decision.get("priority", 999),
            "priority_name": Explainability._get_priority_name(decision.get("priority", 999)),
            "triggered_by": {
                "actions": actions,
                "context_factors": Explainability._get_context_factors(context),
                "place": place.place_type.value
            },
            "reason": decision.get("explanation", "Rule matched based on conditions"),
            "response_actions": decision.get("response", []),
            "sensor_readings": sensor_state or {},
            "timestamp": Explainability._get_timestamp()
        }
        
        return explanation
    
    @staticmethod
    def _get_context_factors(context: Context) -> List[str]:
        """Extract relevant context factors"""
        factors = []
        
        if context.age >= 45:
            factors.append(f"Age: {context.age} (higher risk group)")
        
        if context.conditions:
            factors.append(f"Medical conditions: {', '.join(context.conditions)}")
        
        if context.risk_factors:
            factors.append(f"Risk factors: {', '.join(context.risk_factors)}")
        
        return factors
    
    @staticmethod
    def _get_priority_name(priority: int) -> str:
        """Get human-readable priority name"""
        names = {
            1: "CRITICAL - Immediate action required",
            2: "HIGH - Urgent attention needed",
            3: "MODERATE - Medical consultation recommended",
            4: "LOW - Continue monitoring"
        }
        return names.get(priority, "UNKNOWN")
    
    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    @staticmethod
    def format_for_display(explanation: Dict) -> str:
        """
        Format explanation as human-readable string
        
        Returns:
            Formatted explanation text
        """
        lines = [
            f"DECISION: {explanation['decision_name']}",
            f"Priority: {explanation['priority_name']}",
            "",
            "TRIGGERED BY:",
            f"  Actions: {', '.join(explanation['triggered_by']['actions'])}",
            f"  Place: {explanation['triggered_by']['place']}",
            "",
            "REASON:",
            f"  {explanation['reason']}",
            "",
            "RECOMMENDED ACTIONS:",
        ]
        
        for action in explanation['response_actions']:
            lines.append(f"  • {action.replace('_', ' ').title()}")
        
        if explanation.get('sensor_readings'):
            lines.append("")
            lines.append("SENSOR READINGS:")
            for key, value in explanation['sensor_readings'].items():
                lines.append(f"  {key}: {value}")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_for_log(explanation: Dict) -> str:
        """
        Format explanation as JSON log entry
        
        Returns:
            JSON string
        """
        import json
        return json.dumps(explanation, indent=2)

