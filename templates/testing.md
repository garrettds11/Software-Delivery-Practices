# Testing template

How to write tests and how much is enough. When each test runs, and which results block a merge, is set in the [branch and continuous integration (CI) policy](branch-and-ci-policy.md) (sections 4 and 5).

**Related:** delivery sequence phases 5, Build, and 6, Integrate ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [branch and CI policy](branch-and-ci-policy.md) · [RTM](requirements_traceability.md) · [API design](api.md) · [CI and tool examples](ci-and-tool-examples.md)

## Kinds of test

| Kind | Checks | How many | Tier |
|---|---|---|---|
| **Unit** | One function or class, with no network, database or clock | Most of the tests | Focused and quick |
| **Integration** | Your code with a real database, file system or service | Each boundary | Full, or quick if fast |
| **End-to-end** | A whole user task through the real interface | The few tasks that must never break | Full |

## Rules for unit tests

- One behavior for each test. The name says what is expected: `test_rejects_percent_over_100`.
- Cover the normal case, the edges (zero, empty, maximum) and the invalid input.
- Assert on results, not on how the code got them.
- Same result every run, in any order. Pass in the time, random values and outside calls so a test can control them.
- Replace only what is slow or outside your code. Do not mock the thing being tested.
- A bug fix starts with a test that fails because of the bug.
- Never weaken, skip or delete a test to make it pass. If the requirement changed, change the test and say so.
- Test data is made up: no real personal data or credentials.

## How much is enough

- Every requirement has at least one test, named in the [RTM](requirements_traceability.md).
- New and changed code is covered at {{80}}% of lines or more.
- Coverage shows what was never run, not that the checks are good. Do not write tests with no meaningful assert to raise it.

## Example: Python

The requirement: a discount from 0 to 100 percent is taken off a price in whole cents, and the discount is rounded down.

`discount.py`

```python
def discounted_price(price_cents: int, percent: int) -> int:
    if price_cents < 0:
        raise ValueError("price must not be negative")
    if not 0 <= percent <= 100:
        raise ValueError("percent must be from 0 to 100")
    return price_cents - price_cents * percent // 100
```

`test_discount.py`

```python
import pytest

from discount import discounted_price


@pytest.mark.parametrize(
    ("price", "percent", "expected"),
    [(1000, 10, 900), (1000, 0, 1000), (1000, 100, 0), (999, 10, 900), (0, 50, 0)],
)
def test_takes_percent_off_rounding_discount_down(price, percent, expected):
    assert discounted_price(price, percent) == expected


@pytest.mark.parametrize(("price", "percent"), [(-1, 10), (1000, -1), (1000, 101)])
def test_rejects_invalid_input(price, percent):
    with pytest.raises(ValueError):
        discounted_price(price, percent)
```

Run it:

```bash
pip install pytest pytest-cov
python -m pytest --cov=. --cov-branch --cov-fail-under=80
```

## Example: JavaScript

`discount.js`

```javascript
export function discountedPrice(priceCents, percent) {
  if (priceCents < 0) throw new RangeError("price must not be negative");
  if (percent < 0 || percent > 100) throw new RangeError("percent must be from 0 to 100");
  return priceCents - Math.floor((priceCents * percent) / 100);
}
```

`discount.test.js`

```javascript
import { describe, expect, it } from "vitest";
import { discountedPrice } from "./discount.js";

describe("discountedPrice", () => {
  it.each([
    [1000, 10, 900],
    [1000, 0, 1000],
    [1000, 100, 0],
    [999, 10, 900],
    [0, 50, 0],
  ])("takes the percent off %i at %i%%", (price, percent, expected) => {
    expect(discountedPrice(price, percent)).toBe(expected);
  });

  it.each([
    [-1, 10],
    [1000, -1],
    [1000, 101],
  ])("rejects price %i with percent %i", (price, percent) => {
    expect(() => discountedPrice(price, percent)).toThrow(RangeError);
  });
});
```

Run it, in a project with `"type": "module"` in `package.json`:

```bash
npm install --save-dev vitest @vitest/coverage-v8
npx vitest run --coverage --coverage.thresholds.lines=80
```

The examples hold the whole project to 80%. To measure only changed lines, add a diff coverage tool such as `diff-cover`. Runners for other languages are in [CI and tool examples](ci-and-tool-examples.md).
