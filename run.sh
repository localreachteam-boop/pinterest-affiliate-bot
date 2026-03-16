#!/bin/bash

# Activate the virtual environment
source venv/bin/activate

# Run the experimental real test
echo "Running the real automation pipeline test..."
python real_test.py
