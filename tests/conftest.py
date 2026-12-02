import os
import sys
import time
import socket
import subprocess
import urllib.request
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.edge.options import Options

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:5001"
CAPTURAS = ROOT / "reportes" / "capturas"
CAPTURAS.mkdir(parents=True, exist_ok=True)


@pytest.fixture(scope="session")
def servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as puerto:
        try:
            puerto.bind(("127.0.0.1", 5001))
        except OSError:
            raise RuntimeError("El puerto 5001 esta ocupado. Cierra la aplicacion antes de ejecutar las pruebas.")

    entorno = os.environ.copy()
    entorno["BUS_DB"] = str(ROOT / "pruebas.db")
    entorno["TESTING_MODE"] = "1"

    proceso = subprocess.Popen(
        [sys.executable, str(ROOT / "app.py")],
        cwd=str(ROOT),
        env=entorno,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    listo = False

    for intento in range(40):
        if proceso.poll() is not None:
            raise RuntimeError("La aplicacion se cerro antes de iniciar.")

        try:
            with urllib.request.urlopen(URL + "/login", timeout=1) as respuesta:
                if respuesta.status == 200:
                    listo = True
                    break
        except Exception:
            time.sleep(0.5)

    if not listo:
        proceso.terminate()
        proceso.wait(timeout=5)
        raise RuntimeError("No se pudo iniciar la aplicacion.")

    yield URL

    if proceso.poll() is None:
        proceso.terminate()
        try:
            proceso.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proceso.kill()
            proceso.wait()


@pytest.fixture(autouse=True)
def limpiar_db(servidor):
    peticion = urllib.request.Request(
        servidor + "/__test__/reset",
        data=b"",
        method="POST"
    )
    urllib.request.urlopen(peticion, timeout=5)


@pytest.fixture
def navegador(request):
    opciones = Options()
    opciones.add_argument("--start-maximized")

    driver = webdriver.Edge(options=opciones)
    driver.implicitly_wait(2)

    yield driver

    try:
        driver.save_screenshot(str(CAPTURAS / (request.node.name + ".png")))
    finally:
        driver.quit()


@pytest.fixture
def base_url(servidor):
    return servidor
