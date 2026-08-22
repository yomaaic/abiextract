import unittest

from abiextract.keccak import keccak256

EMPTY = "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
TRANSFER = "ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


class KeccakTest(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(keccak256(b"").hex(), EMPTY)

    def test_event_topic(self):
        digest = keccak256(b"Transfer(address,address,uint256)").hex()
        self.assertEqual(digest, TRANSFER)

    def test_selector_prefix(self):
        digest = keccak256(b"transfer(address,uint256)")
        self.assertEqual(digest[:4].hex(), "a9059cbb")

    def test_multi_block_input(self):
        self.assertEqual(len(keccak256(b"x" * 200)), 32)
