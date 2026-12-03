# Imagen de la interfaz (Bloque 38). Una imagen, un servicio.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero las dependencias (casi nunca cambian) y despues el codigo (cambia seguido):
# asi Docker reutiliza la capa pesada en cada reconstruccion.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8080
HEALTHCHECK --interval=5s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8080/salud')"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
