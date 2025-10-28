#!/bin/bash

# Test runner script for the Agent Backend

echo "🧪 Running Agent Backend Tests"
echo "================================"
echo ""

# Run tests with pytest
echo "📋 Running unit tests..."
pytest tests/ -v --tb=short

echo ""
echo "✅ Testing complete!"

