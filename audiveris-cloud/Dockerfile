# Build a lightweight API container that embeds Audiveris
FROM audiveris/audiveris:latest

# Install Python runtime for the API layer
RUN apt-get update  && apt-get install -y --no-install-recommends python3 python3-pip  && rm -rf /var/lib/apt/lists/*

# App files
WORKDIR /srv
COPY requirements.txt ./
RUN pip3 install --no-cache-dir -r requirements.txt

COPY app ./app
COPY start.sh ./start.sh
RUN chmod +x /srv/start.sh

# Storage for uploads/outputs
RUN mkdir -p /data/in /data/out
VOLUME ["/data"]

# Tweakable defaults
ENV API_PORT=8080     OMR_THREADS=4     OMR_TIMEOUT=900     JAVA_OPTS="-Xms512m -Xmx4g"     UVICORN_WORKERS=2

EXPOSE 8080

# Start both the API (which shells out to `audiveris` binary from base image)
ENTRYPOINT ["/srv/start.sh"]
