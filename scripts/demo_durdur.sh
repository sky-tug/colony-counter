#!/usr/bin/env bash
# Arka planda calisan demo uygulamasini kapatir.
pkill -f "streamlit run app/demo.py" && echo "Demo kapatildi." || echo "Calisan demo yok."
