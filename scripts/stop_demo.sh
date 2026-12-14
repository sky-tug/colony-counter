#!/usr/bin/env bash
# Stops the demo app running in the background.
pkill -f "streamlit run app/demo.py" && echo "Demo stopped." || echo "No demo running."
