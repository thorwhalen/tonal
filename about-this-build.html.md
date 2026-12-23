# About this build

This documentation was built on **2026-12-23 20:49 UTC** from commit c12eb3c on branch main, for **tonal 0.0.29** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | c12eb3cad37b5b73e3c4660a4e129c2a44050115 |
| Branch              | main                                     |
| Tags at this commit | 0.0.29                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/tonal      |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/tonal                                                              |
| Run          | 51434343356                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 47f5e1141997d28f20b6dbba1c671c69daffdc8b (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme sphinxawesome_theme) |
| accent        | #8f3152                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.29, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/tonal && cd tonal
git checkout c12eb3cad37b5b73e3c4660a4e129c2a44050115
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
