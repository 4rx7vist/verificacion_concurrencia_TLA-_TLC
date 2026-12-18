FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jre-headless graphviz fonts-dejavu-core ca-certificates && rm -rf /var/lib/apt/lists/*
ADD --checksum=sha256:b6cd3c359d6b9f5ee8af6699fb8e0e87606cbbff644954fbe79fd8f4b68da6f7 https://github.com/tlaplus/tlaplus/releases/download/v1.8.0/tla2tools.jar /opt/tla2tools.jar
RUN chmod 644 /opt/tla2tools.jar
WORKDIR /taller
COPY verificar.py informe.html ./
ENTRYPOINT ["python", "-u", "verificar.py"]
CMD ["1"]
