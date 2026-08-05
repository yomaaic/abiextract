"""Turn an ABI document into signatures, selectors and topics."""

from typing import Any, Dict, List

from .keccak import keccak256

FUNCTION = "function"
EVENT = "event"
ERROR = "error"
SKIPPED = {"constructor", "fallback", "receive"}


class AbiError(ValueError):
    """Raised when the ABI document cannot be interpreted."""


def canonical_type(entry: Dict[str, Any]) -> str:
    """Return the ABI-canonical type name for one input entry."""
    kind = entry.get("type")
    if not isinstance(kind, str) or not kind:
        raise AbiError("input is missing a type")
    if kind.startswith("tuple"):
        components = entry.get("components")
        if not isinstance(components, list):
            raise AbiError(f"tuple type {kind} has no components")
        inner = ",".join(canonical_type(part) for part in components)
        return f"({inner}){kind[len('tuple'):]}"
    return kind


def signature(entry: Dict[str, Any]) -> str:
    """Build the text signature that gets hashed, e.g. transfer(address,uint256)."""
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        raise AbiError("entry is missing a name")
    inputs = entry.get("inputs", [])
    if not isinstance(inputs, list):
        raise AbiError(f"{name}: inputs must be a list")
    rendered = ",".join(canonical_type(item) for item in inputs)
    return f"{name}({rendered})"


def _record(entry: Dict[str, Any], kind: str) -> Dict[str, Any]:
    text = signature(entry)
    digest = keccak256(text.encode("utf-8")).hex()
    record: Dict[str, Any] = {"name": entry["name"], "signature": text}
    if kind == FUNCTION:
        record["selector"] = "0x" + digest[:8]
        record["state_mutability"] = entry.get("stateMutability", "nonpayable")
    else:
        record["topic"] = "0x" + digest
        if kind == EVENT:
            record["anonymous"] = bool(entry.get("anonymous", False))
    return record


def extract(document: Any) -> Dict[str, List[Dict[str, Any]]]:
    """Group every hashable ABI entry into functions, events and errors."""
    if not isinstance(document, list):
        raise AbiError("ABI root must be a JSON array")
    report: Dict[str, List[Dict[str, Any]]] = {"functions": [], "events": [], "errors": []}
    for entry in document:
        if not isinstance(entry, dict):
            raise AbiError("every ABI entry must be an object")
        kind = entry.get("type", FUNCTION)
        if kind in SKIPPED:
            continue
        if kind not in (FUNCTION, EVENT, ERROR):
            raise AbiError(f"unsupported entry type: {kind}")
        report[kind + "s"].append(_record(entry, kind))
    return report
