A saved Finnish Business ID is seven digits, a hyphen, and a control digit fixed by modulus 11.

[![Checks](https://github.com/bde-labs/fi-business-id-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/fi-business-id-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/fi-business-id-check fi-business-id-check samples/clean.txt
pipx install git+https://github.com/bde-labs/fi-business-id-check
python3 -B -m fi_business_id_check samples/clean.txt
```

```text
fi-business-id 1234567-1
```

The failing sample prints:

```text
error bad-check
```

## What it checks

The file holds one token. One trailing line feed is optional. The token is seven ASCII digits, one ASCII hyphen, and one ASCII digit. The seven digits use weights 7, 9, 10, 5, 8, 4, and 2 from the left. The sum is divided by 11. Remainder 0 requires control digit 0. Remainder 1 is rejected. Any other remainder requires control digit 11 minus the remainder.

The worked token 1234567-1 has products 7, 18, 30, 20, 40, 24, and 14. The sum is 153. The remainder is 10, and the control digit is 1.

A space, a letter, or a missing hyphen is rejected. The tool does not remove grouping characters.

## Scope and non-goals

The tool reads one saved file or standard input. It does not contact a register, resolve a name, or check a personal identity code. It does not accept weights applied in the other direction.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. The tests use the Python standard library and need no network.
