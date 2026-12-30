# Python 3.12 kurulu, küçük bir Linux
FROM python:3.12-slim

# Bundan sonraki her şey bu klasörde yapılır
WORKDIR /project

# PyTorch'un yalnızca işlemci (CPU) sürümü; ekran kartı sürümü birkaç GB daha büyük
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# Kütüphaneler koddan önce kurulur: kod değişince bu adım baştan yapılmaz
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Yalnızca API'nin ihtiyaç duyduğu iki klasör
COPY app/ app/
COPY data/ data/

# Container başlayınca çalışacak komut
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
