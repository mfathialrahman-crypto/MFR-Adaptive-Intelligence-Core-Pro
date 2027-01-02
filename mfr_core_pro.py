#!/usr/bin/env python3
"""
MFR Adaptive Intelligence Core Pro v2.2.28+pro
Evidence → Bayesian Reasoning → Verification → Self-Improvement → Production Decision Layer

Superior production-grade implementation:
- Bayesian-style belief updating with Beta prior
- Proper independence penalty
- Full audit trail
- Conflict resolution with explanatory hypotheses
- Confidence intervals (approximate)
- Actionable improvement suggestions
- Deterministic fingerprinting + versioning
- Production Decision Layer: Expected Utility, Risk-Adjusted Confidence, Ranked Actions
- Strict stability contract enforcement
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any, List, Dict, TypedDict, Optional, Tuple
import json
import math
import uuid
import sys
import argparse
from collections import defaultdict

from version import VERSION

MAX_EVIDENCE_ITEMS = 1000
MAX_CLAIM_LENGTH = 500
MAX_SOURCE_LENGTH = 200
MAX_QUESTION_LENGTH = 1000
MAX_ALTERNATIVES = 20
MAX_ALTERNATIVE_LENGTH = 200
MAX_JSON_BYTES = 1_000_000

PRIOR_STRENGTH = 2.0
INDEPENDENCE_PENALTY = 0.6
MIN_DECISION_CONFIDENCE = 0.3
MAX_DECISION_CONFIDENCE = 0.98

VALID_STABILITY = frozenset({"stable", "provisional", "unstable"})
VALID_STATUS = frozenset({"PROVISIONAL_FINDING", "CONFLICTING_EVIDENCE", "INSUFFICIENT_EVIDENCE"})

class RankedAction(TypedDict):
    action: str
    utility: float
    risk: float



def _is_finite_number(x: Any) -> bool:
    return isinstance(x, (int, float)) and math.isfinite(x)


def _validate_iso8601(s: str) -> None:
    """Raise ValueError if s is not a valid ISO 8601 datetime string."""
    if not isinstance(s, str) or not s.strip():
        raise ValueError("created_at must be a non-empty string")
    try:
        candidate = s.replace("Z", "+00:00") if s.endswith("Z") else s
        datetime.fromisoformat(candidate)
    except Exception as exc:
        raise ValueError("invalid ISO 8601 datetime") from exc
