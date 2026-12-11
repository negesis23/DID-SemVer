from __future__ import annotations

import ast


def _is_tautology(test_node: ast.AST) -> bool:
    if isinstance(test_node, ast.Constant) and test_node.value is True:
        return True
    if isinstance(
        test_node, ast.Compare,
    ) and len(test_node.ops) == 1 and isinstance(test_node.ops[0], ast.Eq):
        if ast.dump(test_node.left) == ast.dump(test_node.comparators[0]):
            return True
    return False
