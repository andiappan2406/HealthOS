"""
Decision Kernel
Core OS component that evaluates rules based on Context, Action, Place

Now supports both traditional rule matching and Lock-Key algorithm
"""

from typing import List, Dict, Optional
from context.context_engine import Context
from place.place_engine import Place
from sensors.sensor_manager import SensorState


def rule_matches(rule: Dict, context: Context, actions: List[str], place: Place) -> bool:
    """
    Check if a rule matches current context, actions, and place
    
    Args:
        rule: Rule definition from rules.yaml
        context: Current user context
        actions: List of detected actions
        place: Current place
    
    Returns:
        True if rule matches, False otherwise
    """
    # Check context requirements
    if "context" in rule:
        ctx_req = rule["context"]
        
        # Age requirement
        if "age_min" in ctx_req:
            if context.age < ctx_req["age_min"]:
                return False
        
        # Condition requirements
        if "requires_condition" in ctx_req:
            if not context.has_condition(ctx_req["requires_condition"]):
                return False
        
        # Risk factor requirements
        if "requires_risk_factor" in ctx_req:
            if not context.has_risk_factor(ctx_req["requires_risk_factor"]):
                return False
    
    # Check action requirements
    if "actions" in rule and rule["actions"]:
        required_actions = rule["actions"]
        # All required actions must be present
        if not all(action in actions for action in required_actions):
            return False
    
    # Check place requirements
    if "place" in rule:
        place_req = rule["place"]
        if place_req != "ANY":
            if place.place_type.value != place_req:
                return False
    
    return True


def evaluate(context: Context, actions: List[str], place: Place, 
            rules: List[Dict], use_lock_key: bool = False,
            sensor_state: Optional[SensorState] = None,
            history: Optional[Dict] = None) -> Optional[Dict]:
    """
    Evaluate all rules and return the highest priority match
    
    Args:
        context: Current user context
        actions: List of detected actions
        place: Current place
        rules: List of all rules
        use_lock_key: If True, use Lock-Key algorithm (more strict)
        sensor_state: Sensor state (required for lock-key)
        history: Patient history (required for lock-key)
    
    Returns:
        Highest priority matching rule, or None if no match
    """
    # Use Lock-Key algorithm if requested
    if use_lock_key and sensor_state is not None and history is not None:
        try:
            from kernel.lock_key_engine import evaluate_with_lock_key
            return evaluate_with_lock_key(context, actions, place, sensor_state, history, rules)
        except ImportError:
            # Fallback to traditional matching
            pass
    
    # Traditional rule matching (backward compatible)
    triggered_rules = []
    
    for rule in rules:
        if rule_matches(rule, context, actions, place):
            triggered_rules.append(rule)
    
    if not triggered_rules:
        return None
    
    # Sort by priority (lower number = higher priority)
    triggered_rules.sort(key=lambda r: r.get("priority", 999))
    
    # Return highest priority rule
    return triggered_rules[0]


def get_matching_rules(context: Context, actions: List[str], place: Place,
                       rules: List[Dict]) -> List[Dict]:
    """
    Get all matching rules (for analysis/debugging)
    
    Returns:
        List of all matching rules, sorted by priority
    """
    triggered = []
    
    for rule in rules:
        if rule_matches(rule, context, actions, place):
            triggered.append(rule)
    
    triggered.sort(key=lambda r: r.get("priority", 999))
    return triggered

