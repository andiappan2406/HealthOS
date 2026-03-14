"""
Priority Resolver
Resolves conflicts when multiple rules trigger
Ensures highest priority decision is always chosen
"""

from typing import List, Dict, Optional


class PriorityResolver:
    """Resolves priority conflicts in rule evaluation"""
    
    # Priority levels (lower = higher priority)
    CRITICAL = 1
    HIGH = 2
    MODERATE = 3
    LOW = 4
    
    @staticmethod
    def resolve(triggered_rules: List[Dict]) -> Optional[Dict]:
        """
        Resolve multiple triggered rules to single decision
        
        Args:
            triggered_rules: List of rules that matched
        
        Returns:
            Highest priority rule
        """
        if not triggered_rules:
            return None
        
        # Sort by priority
        sorted_rules = sorted(triggered_rules, key=lambda r: r.get("priority", 999))
        
        # Get highest priority
        highest = sorted_rules[0]
        highest_priority = highest.get("priority", 999)
        
        # If multiple rules have same highest priority, check for overrides
        same_priority = [r for r in sorted_rules if r.get("priority", 999) == highest_priority]
        
        if len(same_priority) > 1:
            # Check for override rules (e.g., ECG always wins)
            override = PriorityResolver._check_overrides(same_priority)
            if override:
                return override
        
        return highest
    
    @staticmethod
    def _check_overrides(rules: List[Dict]) -> Optional[Dict]:
        """
        Check for override conditions (e.g., ECG abnormality overrides everything)
        
        Returns:
            Override rule if found, None otherwise
        """
        # ECG abnormalities always override
        for rule in rules:
            if "ECG_ABNORMALITY" in rule.get("actions", []):
                return rule
        
        # Severe oxygen drop overrides moderate issues
        for rule in rules:
            if "SEVERE_OXYGEN_DROP" in rule.get("actions", []):
                return rule
        
        return None
    
    @staticmethod
    def get_priority_name(priority: int) -> str:
        """Get human-readable priority name"""
        names = {
            1: "CRITICAL",
            2: "HIGH",
            3: "MODERATE",
            4: "LOW"
        }
        return names.get(priority, "UNKNOWN")
    
    @staticmethod
    def should_escalate(rule: Dict) -> bool:
        """Check if rule requires immediate escalation"""
        return rule.get("priority", 999) <= 2

