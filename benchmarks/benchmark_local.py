"""Run from the repository root with the release wheel and json-logic from README.md.

Standard output is a Markdown table. Environment details go to standard error.
"""

import json
import platform
import sys
from importlib.metadata import version
from time import perf_counter_ns

try:
    import jsonlogic_fast as fast
    from json_logic import jsonLogic
except ImportError as exc:
    raise SystemExit(f"{exc}. Install the benchmark dependencies from README.md.") from exc


COUNT = 10_000
ROUNDS = 6
BASELINE = f"json-logic {version('json-logic')}"

SIMPLE = {">=": [{"var": "subtotal"}, 50]}
COMPLEX = {
    "if": [
        {
            "and": [
                {"==": [{"var": "customer.tier"}, "gold"]},
                {">=": [{"*": [{"var": "price"}, {"var": "quantity"}]}, 50]},
            ]
        },
        "free",
        "standard",
    ]
}


def workloads():
    yield "Simple", SIMPLE, [{"subtotal": i % 100} for i in range(COUNT)]
    yield "Complex", COMPLEX, [
        {
            "customer": {"tier": "gold" if i % 2 else "silver"},
            "price": 1 + (i // 2) % 50,
            "quantity": 1 + (i // 100) % 4,
        }
        for i in range(COUNT)
    ]


def measure(name, rule, contexts):
    # Prepare each API's native inputs once. Parsing inside evaluate() is timed.
    rule_json = json.dumps(rule)
    encoded = [json.dumps(context) for context in contexts]
    compiled = fast.CompiledRule(rule_json)
    engines = [
        (BASELINE, lambda: [jsonLogic(rule, c) for c in contexts]),
        (
            "jsonlogic-fast · `evaluate`",
            lambda: [fast.evaluate(rule_json, c) for c in encoded],
        ),
        (
            "jsonlogic-fast · `CompiledRule.evaluate`",
            lambda: [compiled.evaluate(c) for c in encoded],
        ),
    ]

    # Warm up every path and check every output before collecting timings.
    expected = engines[0][1]()
    for label, run in engines[1:]:
        for index, (actual, reference) in enumerate(zip(run(), expected)):
            if type(actual) is not type(reference) or actual != reference:
                raise ValueError(
                    f"{name} input {index}: {label} returned {actual!r}, "
                    f"json-logic returned {reference!r}"
                )

    elapsed = {label: 0 for label, _ in engines}
    for round_index in range(ROUNDS):
        # Rotate the starting engine so each runs first, middle and last equally.
        offset = round_index % len(engines)
        for label, run in engines[offset:] + engines[:offset]:
            start = perf_counter_ns()
            results = run()
            elapsed[label] += perf_counter_ns() - start
            del results

    for label, total_ns in elapsed.items():
        ns_per_op = total_ns / (ROUNDS * len(contexts))
        speedup = elapsed[BASELINE] / total_ns
        yield (
            f"| {name} | {label} | {1e9 / ns_per_op:,.0f} | "
            f"{ns_per_op / 1e3:.3f} | {speedup:.2f}× |"
        )


def main():
    core_version = json.loads(fast.get_core_info())["version"]
    if (
        getattr(fast, "__version__", None) != core_version
        or version("jsonlogic-fast") != core_version
    ):
        raise SystemExit(
            f"Missing or inconsistent binding version (core {core_version} at {fast.__file__}). "
            "Reinstall the local release build in a clean environment."
        )
    try:
        jsonLogic(SIMPLE, {"subtotal": 50})
    except (TypeError, NameError) as exc:
        raise SystemExit(
            "This json-logic build is incompatible with Python 3. "
            "Install the revision pinned in README.md."
        ) from exc

    print(
        f"{platform.python_implementation()} {platform.python_version()}, "
        f"{platform.system()} {platform.release()} {platform.machine()}, "
        f"jsonlogic-fast {core_version}, {BASELINE}, "
        f"{ROUNDS} rounds of {COUNT:,} evaluations per row",
        file=sys.stderr,
    )
    rows = [row for workload in workloads() for row in measure(*workload)]
    print("| Rule | Python API | Ops/sec | Mean µs/op | Speedup |")
    print("| --- | --- | ---: | ---: | ---: |")
    print(*rows, sep="\n")


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    main()
