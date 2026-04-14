#!/bin/bash
# Run all tests with coverage

echo "Running test suite..."
echo "===================="

pytest -v --tb=short

echo ""
echo "Test Summary:"
echo "============="
pytest --collect-only -q

echo ""
echo "To run specific tests:"
echo "  pytest tests/test_risk_manager.py"
echo "  pytest tests/test_strategies.py"
echo "  pytest tests/test_indicators.py"
