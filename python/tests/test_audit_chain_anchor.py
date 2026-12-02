"""Regression tests for the audit_chain hardening: empty-chain rejection and the
external tip/count anchor that closes tail truncation."""
import pytest

from algovoi_substrate import audit_chain as ac
from algovoi_substrate.audit_chain import AuditChainError, verify_audit_chain


def _build(n=3):
    rows = []
    prev_hash = None
    for i in range(n):
        payload = {"event": "row", "i": i}
        ch = ac._hash_payload(payload)
        rows.append({
            "chain_position": i,
            "prev_hash": prev_hash,
            "content_hash": ch,
            "payload": payload,
        })
        prev_hash = ch
    return rows


def test_full_chain_verifies():
    verify_audit_chain(_build(3))  # no raise


def test_empty_chain_rejected():
    with pytest.raises(AuditChainError):
        verify_audit_chain([])


def test_tail_truncation_caught_with_anchor():
    rows = _build(3)
    tip = rows[-1]["content_hash"]
    verify_audit_chain(rows, expect_tip=tip, expect_count=3)  # full + correct anchor

    truncated = rows[:-1]
    verify_audit_chain(truncated)  # no anchor -> still passes (the known gap)
    with pytest.raises(AuditChainError):
        verify_audit_chain(truncated, expect_count=3)
    with pytest.raises(AuditChainError):
        verify_audit_chain(truncated, expect_tip=tip)
