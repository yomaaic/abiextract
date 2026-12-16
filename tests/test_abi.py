import unittest

from abiextract.abi import AbiError, canonical_type, extract, signature
from abiextract.cli import format_report

TOKEN_ABI = [
    {
        "type": "function",
        "name": "transfer",
        "stateMutability": "nonpayable",
        "inputs": [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint256"}],
        "outputs": [{"name": "", "type": "bool"}],
    },
    {
        "type": "function",
        "name": "balanceOf",
        "stateMutability": "view",
        "inputs": [{"name": "owner", "type": "address"}],
        "outputs": [],
    },
    {
        "type": "event",
        "name": "Transfer",
        "anonymous": False,
        "inputs": [
            {"name": "from", "type": "address", "indexed": True},
            {"name": "to", "type": "address", "indexed": True},
            {"name": "value", "type": "uint256", "indexed": False},
        ],
    },
    {"type": "error", "name": "NotOwner", "inputs": []},
    {"type": "constructor", "inputs": []},
]


class SignatureTest(unittest.TestCase):
    def test_flat_signature(self):
        self.assertEqual(signature(TOKEN_ABI[0]), "transfer(address,uint256)")

    def test_tuple_components_are_inlined(self):
        entry = {
            "name": "fill",
            "inputs": [
                {"type": "tuple", "components": [{"type": "address"}, {"type": "uint256"}]},
                {"type": "tuple[]", "components": [{"type": "bytes32"}]},
            ],
        }
        self.assertEqual(signature(entry), "fill((address,uint256),(bytes32)[])")

    def test_missing_name_is_rejected(self):
        with self.assertRaises(AbiError):
            signature({"inputs": []})

    def test_type_is_required(self):
        with self.assertRaises(AbiError):
            canonical_type({})


class ExtractTest(unittest.TestCase):
    def test_selectors_and_topics(self):
        report = extract(TOKEN_ABI)
        selectors = {item["signature"]: item["selector"] for item in report["functions"]}
        self.assertEqual(selectors["transfer(address,uint256)"], "0xa9059cbb")
        self.assertEqual(selectors["balanceOf(address)"], "0x70a08231")
        topic = report["events"][0]["topic"]
        self.assertEqual(topic, "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef")

    def test_constructor_is_skipped(self):
        report = extract(TOKEN_ABI)
        self.assertEqual(len(report["functions"]), 2)
        self.assertEqual(len(report["events"]), 1)
        self.assertEqual(len(report["errors"]), 1)

    def test_non_array_root_is_rejected(self):
        with self.assertRaises(AbiError):
            extract({"abi": TOKEN_ABI})

    def test_unknown_entry_type(self):
        with self.assertRaises(AbiError):
            extract([{"type": "banana"}])


class ReportTest(unittest.TestCase):
    def test_sorted_output_is_ordered(self):
        report = extract(TOKEN_ABI)
        lines = format_report(report, False, False, True).splitlines()
        self.assertEqual(lines, sorted(lines))

    def test_default_order_follows_file(self):
        report = extract(TOKEN_ABI)
        lines = format_report(report, True, False).splitlines()
        self.assertTrue(lines[0].endswith("transfer(address,uint256)"))
