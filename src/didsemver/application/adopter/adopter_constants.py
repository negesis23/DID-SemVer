from __future__ import annotations

TEST_DIRS = frozenset({"tests", "test", "__tests__", "spec", "specs", "e2e", "integration", "features"})

TEST_SUBSTRINGS = ("test_", "_test.", ".test.", ".spec.", "_spec.")

TEST_CAMEL_SUFFIXES = ("Test", "Tests", "Spec", "Specs")

SKIP_ROOT_FILES = frozenset({"setup.py", "conftest.py", "manage.py"})
