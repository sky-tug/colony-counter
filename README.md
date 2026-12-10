# colony-counter

Automated bacterial colony counting on Petri dish images (AGAR dataset) using classical image processing.
CENG471 Introduction to Image Processing, 2026-2027 Fall.

## Kurulum
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip freeze > requirements.lock.txt   # kesin sürümleri kaydet
```

## Veri
AGAR veri seti: https://agar.neurosys.com (CC BY-NC 2.0).
Görüntüler `data/` altına konur ve depoya girmez. Sadece `data/splits/dev.txt` ve `data/splits/test.txt` depoya girer.

## Çalıştırma
(A2 aşamasında eklenecek) örnek: `python scripts/run_eval.py --split dev`
