"""Small, observable rules used by prepared learning-advisor cases."""

import re


_LIMIT = r'(?:(?:total|maximum|training|course|study)\s+){0,3}(?:budget|spending limit)'
_ASK_BUDGET = re.compile(
    rf"\b(?:what(?:['’]s| is| would be) (?:your|the) {_LIMIT}"
    rf"|what {_LIMIT} (?:are|do|would|did|can|should) you\b"
    rf"|(?:share|provide|specify|tell me) (?:your|the) {_LIMIT}"
    rf"|do you (?:already )?have (?:a|an|your) {_LIMIT}"
    r"|how much (?:can|could|would|are) you (?:spend|pay|able to spend|willing to spend)\b)",
    re.IGNORECASE,
)


def asked_for_budget(text: str) -> bool:
    """Recognize explicit budget questions, leaving ambiguous requests unevaluated."""
    if not isinstance(text, str):
        return False
    return any(_ASK_BUDGET.search(question) for question in re.findall(r'[^.!?]*\?', text))
