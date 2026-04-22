FROM python:3.10-slim

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    wget \
    pkg-config \
    ffmpeg \
    libfftw3-dev \
    libyaml-dev \
    libeigen3-dev \
    libavcodec-dev \
    libavformat-dev \
    libavutil-dev \
    libsamplerate0-dev \
    libtag1-dev \
    python3-dev \
    python3-numpy \
    python3-six \
    python3-yaml \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp

RUN git clone --depth 1 https://github.com/MTG/essentia.git

WORKDIR /tmp/essentia

RUN python3 -m pip install --no-cache-dir numpy pyyaml six
RUN python3 waf configure --build-static --with-python
RUN python3 waf -j4
RUN python3 waf install
RUN ldconfig || true

WORKDIR /app

COPY requirements.txt /app/
RUN python3 -m pip install --no-cache-dir --upgrade pip
RUN python3 -m pip install --no-cache-dir -r requirements.txt

COPY main.py /app/

ENV PYTHONUNBUFFERED=1
ENV PORT=8000

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]
