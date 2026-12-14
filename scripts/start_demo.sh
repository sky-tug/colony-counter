#!/usr/bin/env bash
# Starts the demo app without a terminal and opens it in the browser.
# The "Colony Counter" desktop icon runs this file.

cd "$(dirname "$0")/.." || exit 1          # go to the project folder
PORT=8501
URL="http://localhost:$PORT"

# If the app is already running, do not start it again; just open the browser
if ! curl -s "$URL" > /dev/null 2>&1; then
    # use streamlit from the project's .venv directly (not conda)
    nohup .venv/bin/streamlit run app/demo.py \
        --server.port "$PORT" --server.headless true \
        > /tmp/colony_demo.log 2>&1 &
    # wait at most 30 seconds for the server to be ready
    for i in $(seq 1 30); do
        curl -s "$URL" > /dev/null 2>&1 && break
        sleep 1
    done
fi

xdg-open "$URL"
