FROM python
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE =1 PYTHONNUMBUFFERED=1
COPY /requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ .
RUN useradd --create-home appuser
USER useradd
EXPOSE 8501
CMD ["streamit", "run","app.py", "--server.address=0.0.0.0", "--server.port=8501"]