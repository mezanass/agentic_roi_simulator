"""KPI Calculation Agent - Calculates KPIs from LLM-generated formulas"""
from typing import Any, Dict, List, Optional
import re
import operator
from app.agents.base import BaseAgent
from app.models.outputs import CalculatedKPI, KPIVariable


class KPICalculationAgent(BaseAgent):
    """
    Calculates KPIs from LLM-generated formulas and variable mappings.
    Uses safe formula evaluation without exec/eval.
    """
    
    # Supported operators for safe evaluation
    OPERATORS = {
        '+': operator.add,
        '-': operator.sub,
        '*': operator.mul,
        '/': operator.truediv,
        '%': operator.mod,
    }
    
    def __init__(self):
        super().__init__(name="KPICalculationAgent", llm_client=None)
    
    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate KPIs using the provided context and any additional inputs.
        
        Args:
            payload: {
                "pending_kpis": List of CalculatedKPI dicts with status="pending"
                "context": {
                    "validated_inputs": user inputs,
                    "calculations": calculated metrics
                },
                "additional_inputs": Optional dict of new inputs from user
            }
            
        Returns:
            {"calculated_kpis": List of CalculatedKPI dicts with updated values}
        """
        pending_kpis = payload.get("pending_kpis", [])
        context = payload.get("context", {})
        additional_inputs = payload.get("additional_inputs", {})
        
        # Build available values from context
        available_values = self._build_value_context(
            context.get("validated_inputs", {}),
            context.get("calculations", {}),
            additional_inputs
        )
        
        calculated_kpis = []
        for kpi_data in pending_kpis:
            kpi = self._calculate_single_kpi(kpi_data, available_values)
            calculated_kpis.append(kpi)
            
        return {"calculated_kpis": calculated_kpis}
    
    def _build_value_context(
        self,
        validated_inputs: Dict[str, Any],
        calculations: Dict[str, Any],
        additional_inputs: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Build a flat dictionary of all available values for KPI calculation.
        """
        values = {}
        
        # Add validated inputs (U1-U21, D1.1, D1.2, etc.)
        for key, val in validated_inputs.items():
            if isinstance(val, (int, float)):
                values[key.lower()] = float(val)
                values[key] = float(val)  # Keep original case too
        
        # Add financial metrics
        fin = calculations.get("financial_metrics", {})
        for key, val in fin.items():
            if isinstance(val, (int, float)) and val is not None:
                values[key] = float(val)
                # Common aliases
                if key == "annual_opex_postai":
                    values["opex"] = float(val)
                    values["opex_postai"] = float(val)
                if key == "annual_opex_baseline":
                    values["opex_baseline"] = float(val)
                if key == "annual_gross_savings":
                    values["savings"] = float(val)
                    values["gross_savings"] = float(val)
        
        # Add workforce metrics
        wf = calculations.get("workforce_metrics", {})
        for key, val in wf.items():
            if isinstance(val, (int, float)) and val is not None:
                values[key] = float(val)
                if key == "annual_labor_cost_savings":
                    values["labor_savings"] = float(val)
        
        # Add domain metrics
        dm = calculations.get("domain_metrics", {})
        for domain_id, domain_data in dm.items():
            if isinstance(domain_data, dict):
                for key, val in domain_data.items():
                    if isinstance(val, (int, float)):
                        values[f"{domain_id}_{key}"] = float(val)
                        values[key] = float(val)
        
        # Add additional inputs (from follow-up request)
        for key, val in additional_inputs.items():
            if isinstance(val, (int, float)):
                values[key.lower()] = float(val)
                values[key] = float(val)
                # Common aliases for U21
                if key.upper() == "U21":
                    values["transactions"] = float(val)
                    values["volume"] = float(val)
        
        return values
    
    def _calculate_single_kpi(
        self,
        kpi_data: Dict[str, Any],
        available_values: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Calculate a single KPI and update its status.
        """
        variables = kpi_data.get("variables", [])
        missing_inputs = []
        resolved_vars = {}
        
        # Resolve each variable
        for var in variables:
            var_name = var.get("variable_name", "")
            source_key = var.get("source_key", "")
            
            # Try to find value
            value = None
            for key in [source_key, source_key.lower(), var_name, var_name.lower()]:
                if key in available_values:
                    value = available_values[key]
                    break
            
            # Update variable with value
            var["value"] = value
            if value is not None:
                resolved_vars[var_name.lower()] = value
            else:
                missing_inputs.append(f"{source_key}: {var.get('human_label', var_name)}")
        
        # Try to calculate if no missing inputs
        if not missing_inputs:
            try:
                formula = kpi_data.get("formula", "")
                calculated_value = self._safe_evaluate(formula, resolved_vars)
                return {
                    **kpi_data,
                    "status": "calculated",
                    "calculated_value": round(calculated_value, 2),
                    "variables": variables,
                    "missing_inputs": []
                }
            except Exception as e:
                return {
                    **kpi_data,
                    "status": "error",
                    "calculated_value": None,
                    "variables": variables,
                    "missing_inputs": [],
                    "error_message": str(e)
                }
        
        return {
            **kpi_data,
            "status": "pending",
            "calculated_value": None,
            "variables": variables,
            "missing_inputs": missing_inputs
        }
    
    def _safe_evaluate(self, formula: str, variables: Dict[str, float]) -> float:
        """
        Safely evaluate a simple arithmetic formula.
        Supports: +, -, *, /, parentheses, and variable substitution.
        """
        # Normalize formula
        expr = formula.lower().strip()
        
        # Replace variable names with their values
        # Sort by length (longest first) to avoid partial replacements
        for var_name in sorted(variables.keys(), key=len, reverse=True):
            value = variables[var_name]
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(var_name) + r'\b'
            expr = re.sub(pattern, str(value), expr, flags=re.IGNORECASE)
        
        # Validate expression contains only allowed characters
        allowed = set('0123456789.+-*/() ')
        if not all(c in allowed for c in expr):
            raise ValueError(f"Invalid characters in formula: {expr}")
        
        # Use Python's ast for safe evaluation
        try:
            # Simple tokenization and evaluation
            result = self._eval_expr(expr)
            return result
        except Exception as e:
            raise ValueError(f"Could not evaluate formula '{formula}': {e}")
    
    def _eval_expr(self, expr: str) -> float:
        """Simple recursive descent parser for arithmetic expressions."""
        expr = expr.replace(' ', '')
        pos = [0]  # Use list for mutability in nested function
        
        def parse_number():
            start = pos[0]
            while pos[0] < len(expr) and (expr[pos[0]].isdigit() or expr[pos[0]] == '.'):
                pos[0] += 1
            if start == pos[0]:
                raise ValueError("Expected number")
            return float(expr[start:pos[0]])
        
        def parse_factor():
            if pos[0] < len(expr) and expr[pos[0]] == '(':
                pos[0] += 1  # skip '('
                result = parse_expression()
                if pos[0] < len(expr) and expr[pos[0]] == ')':
                    pos[0] += 1  # skip ')'
                return result
            elif pos[0] < len(expr) and expr[pos[0]] == '-':
                pos[0] += 1
                return -parse_factor()
            else:
                return parse_number()
        
        def parse_term():
            result = parse_factor()
            while pos[0] < len(expr) and expr[pos[0]] in '*/':
                op = expr[pos[0]]
                pos[0] += 1
                right = parse_factor()
                if op == '*':
                    result *= right
                else:
                    if right == 0:
                        raise ValueError("Division by zero")
                    result /= right
            return result
        
        def parse_expression():
            result = parse_term()
            while pos[0] < len(expr) and expr[pos[0]] in '+-':
                op = expr[pos[0]]
                pos[0] += 1
                right = parse_term()
                if op == '+':
                    result += right
                else:
                    result -= right
            return result
        
        result = parse_expression()
        if pos[0] != len(expr):
            raise ValueError(f"Unexpected character at position {pos[0]}")
        return result
