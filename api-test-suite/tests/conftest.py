"""
conftest.py — Pytest configuration and shared utilities.
"""

import pytest


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (use -m 'not slow' to skip)"
    )


def pytest_collection_modifyitems(items):
    """Auto-mark any test with 'multi_city' in the name as potentially slow."""
    for item in items:
        if "multi_city" in item.nodeid.lower():
            item.add_marker(pytest.mark.slow)
