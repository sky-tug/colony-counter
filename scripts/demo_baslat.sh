#!/usr/bin/env bash
# Demo uygulamasini terminal acmadan baslatir ve tarayicida acar.
# Masaustundeki "Koloni Sayaci" simgesi bu dosyayi calistirir.

cd "$(dirname "$0")/.." || exit 1          # proje klasorune gec
PORT=8501
URL="http://localhost:$PORT"

# Uygulama zaten calisiyorsa yeniden baslatma, sadece tarayiciyi ac
if ! curl -s "$URL" > /dev/null 2>&1; then
    # conda yerine dogrudan projenin .venv icindeki streamlit kullanilir
    nohup .venv/bin/streamlit run app/demo.py \
        --server.port "$PORT" --server.headless true \
        > /tmp/koloni_demo.log 2>&1 &
    # sunucu hazir olana kadar en fazla 30 saniye bekle
    for i in $(seq 1 30); do
        curl -s "$URL" > /dev/null 2>&1 && break
        sleep 1
    done
fi

xdg-open "$URL"
