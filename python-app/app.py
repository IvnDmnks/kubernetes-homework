import logging
import os
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from flask import Flask, jsonify, request

VERSION = '2.0'
MAX_SECONDS = 15

app = Flask(__name__)


@app.route('/api/message')
def message():
    return jsonify(message='Hello from Python!', application='Kubernetes homework')


@app.route('/api/info')
def info():
    return jsonify(hostname=socket.gethostname(), version=VERSION)


def count_primes(seconds):
    start = time.time()
    count = 0
    n = 2
    while time.time() - start < seconds:
        if all(n % d for d in range(2, int(n**0.5) + 1)):
            count += 1
        n += 1
    return count, time.time() - start


@app.route('/api/compute')
def compute():
    try:
        seconds = float(request.args.get('seconds', 1))
    except ValueError:
        seconds = 1.0
    seconds = max(0.0, min(seconds, MAX_SECONDS))
    result, elapsed = count_primes(seconds)
    return jsonify(
        hostname=socket.gethostname(),
        execution_time=round(elapsed, 2),
        calculation='prime numbers',
        result=result,
    )


@app.route('/health')
def health():
    return jsonify(status='ok'), 200


def send_request(i, backend_url, duration):
    try:
        r = requests.get(
            backend_url + '/api/compute',
            params={'seconds': duration},
            timeout=duration + 30,
        )
        data = r.json()
        logging.info(
            'request %d: status=%s pod=%s time=%s',
            i,
            r.status_code,
            data.get('hostname'),
            data.get('execution_time'),
        )
    except Exception as e:
        logging.error('request %d failed: %s', i, e)


def run_load_generator():
    backend_url = os.environ['BACKEND_URL'].rstrip('/')
    interval = float(os.environ['REQUEST_INTERVAL'])
    duration = float(os.environ['COMPUTE_DURATION'])
    concurrency = int(os.environ['CONCURRENT_REQUESTS'])
    logging.info(
        'load generator started: url=%s interval=%s duration=%s concurrency=%s',
        backend_url,
        interval,
        duration,
        concurrency,
    )
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        batch = 0
        while True:
            batch += 1
            logging.info('batch %d', batch)
            futures = [
                pool.submit(send_request, i, backend_url, duration)
                for i in range(concurrency)
            ]
            for f in futures:
                f.result()
            time.sleep(interval)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(message)s',
    )
    mode = os.environ.get('APP_MODE', 'server')
    if mode == 'load-generator':
        run_load_generator()
    elif mode == 'server':
        app.run(host='0.0.0.0', port=5000, threaded=True)
    else:
        logging.error('unknown APP_MODE: %s', mode)
        sys.exit(1)