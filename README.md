# abiextract

ABI files are noisy. You usually want one hash out of them: the 4-byte
selector for `transfer`, or the topic0 value for `Transfer`. This walks the
JSON array and prints signatures next to their keccak-256 prefixes.

- functions hash to `0x` plus the first 4 bytes of keccak256(signature)
- events hash to the full 32-byte keccak256(signature), ready for topic0
- custom errors hash the same way as events
- tuple inputs are flattened into their components before hashing
- constructor, fallback and receive entries are skipped
- keccak-256 lives in-tree, no hash dependency is pulled in

## Usage

    python -m abiextract.cli token.abi.json --selectors
    python -m abiextract.cli token.abi.json --topics
    python -m abiextract.cli token.abi.json --json

Real output:

    $ python -m abiextract.cli token.abi.json --selectors
    0xa9059cbb  transfer(address,uint256)
    0x70a08231  balanceOf(address)

## Caveats

- The root of the file must be a JSON array. Hardhat artifacts wrap the ABI
  in an object, so pull out the `abi` key first.
- `--selectors` and `--topics` cannot be combined.
- Exit code 2 means the file was missing or the JSON did not parse.

## Tests

    python -m unittest discover -s tests
