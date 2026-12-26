"""Run with the installed wheel in an isolated interpreter."""

import json
import sys
from importlib.metadata import version

import jsonlogic_fast as fast

expected = sys.argv[1]
assert version("jsonlogic-fast") == fast.__version__ == expected
assert json.loads(fast.get_core_info())["version"] == expected
assert fast.evaluate('{">=":[{"var":"subtotal"},50]}', '{"subtotal":50}') is True

rule = fast.CompiledRule(
    '{"if":[{"and":[{"==":[{"var":"tier"},"gold"]},'
    '{">=":[{"*":[{"var":"price"},{"var":"qty"}]},50]}]},"free","standard"]}'
)
orders = ['{"tier":"gold","price":25,"qty":2}', '{"tier":"silver","price":25,"qty":2}']
assert rule.evaluate(orders[0]) == "free"
assert rule.evaluate_batch(orders) == ["free", "standard"]
print("Python smoke passed", fast.__version__, fast.__file__)
