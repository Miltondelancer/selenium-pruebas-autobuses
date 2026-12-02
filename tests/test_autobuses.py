from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def entrar(navegador, base_url):
    navegador.get(base_url + "/login")
    navegador.find_element(By.ID, "usuario").send_keys("admin")
    navegador.find_element(By.ID, "clave").send_keys("admin123")
    navegador.find_element(By.ID, "entrar").click()

    WebDriverWait(navegador, 5).until(
        EC.presence_of_element_located((By.ID, "buscar"))
    )


def registrar(navegador, placa="A123456", marca="Mercedes", capacidad="40"):
    navegador.find_element(By.LINK_TEXT, "Nuevo autobus").click()
    navegador.find_element(By.ID, "placa").send_keys(placa)
    navegador.find_element(By.ID, "marca").send_keys(marca)
    navegador.find_element(By.ID, "capacidad").send_keys(capacidad)
    url_anterior = navegador.current_url
    navegador.find_element(By.ID, "guardar").click()
    WebDriverWait(navegador, 10).until(lambda driver: driver.current_url != url_anterior or driver.find_elements(By.CLASS_NAME, "mensaje"))

def preparar_bus(navegador, base_url):
    entrar(navegador, base_url)
    registrar(navegador)


def mensaje(navegador):
    return WebDriverWait(navegador, 5).until(
        EC.visibility_of_element_located((By.CLASS_NAME, "mensaje"))
    )


def test_login_correcto(navegador, base_url):
    entrar(navegador, base_url)
    assert "/buses" in navegador.current_url


def test_login_incorrecto(navegador, base_url):
    navegador.get(base_url + "/login")
    navegador.find_element(By.ID, "usuario").send_keys("otro")
    navegador.find_element(By.ID, "clave").send_keys("12345")
    navegador.find_element(By.ID, "entrar").click()
    assert "incorrectos" in mensaje(navegador).text


def test_login_campos_vacios(navegador, base_url):
    navegador.get(base_url + "/login")
    navegador.find_element(By.ID, "entrar").click()
    assert navegador.find_element(By.ID, "usuario").get_attribute("required")


def test_registrar_bus(navegador, base_url):
    entrar(navegador, base_url)
    registrar(navegador)
    assert "A123456" in navegador.page_source
    assert "registrado correctamente" in mensaje(navegador).text


def test_placa_duplicada(navegador, base_url):
    preparar_bus(navegador, base_url)
    registrar(navegador, "A123456", "Volvo", "35")
    assert "ya esta registrada" in mensaje(navegador).text


def test_capacidad_invalida_al_registrar(navegador, base_url):
    entrar(navegador, base_url)
    navegador.find_element(By.LINK_TEXT, "Nuevo autobus").click()
    navegador.find_element(By.ID, "placa").send_keys("B123456")
    navegador.find_element(By.ID, "marca").send_keys("Volvo")
    capacidad = navegador.find_element(By.ID, "capacidad")
    navegador.execute_script("arguments[0].removeAttribute('min')", capacidad)
    capacidad.send_keys("0")
    url_anterior = navegador.current_url
    navegador.find_element(By.ID, "guardar").click()
    WebDriverWait(navegador, 10).until(lambda driver: driver.current_url != url_anterior or driver.find_elements(By.CLASS_NAME, "mensaje"))
    assert "entre 1 y 100" in mensaje(navegador).text


def test_consultar_autobuses(navegador, base_url):
    preparar_bus(navegador, base_url)
    assert "A123456" in navegador.page_source
    assert "Mercedes" in navegador.page_source


def test_lista_vacia(navegador, base_url):
    entrar(navegador, base_url)
    assert "No hay autobuses registrados" in navegador.page_source


def test_busqueda_sin_resultados(navegador, base_url):
    preparar_bus(navegador, base_url)
    navegador.find_element(By.ID, "buscar").send_keys("NO-EXISTE")
    assert navegador.find_element(By.ID, "sin-resultados").is_displayed()


def test_editar_autobus(navegador, base_url):
    preparar_bus(navegador, base_url)
    navegador.find_element(By.LINK_TEXT, "Editar").click()
    marca = navegador.find_element(By.ID, "marca")
    marca.clear()
    marca.send_keys("Volvo")
    url_anterior = navegador.current_url
    navegador.find_element(By.ID, "guardar").click()
    WebDriverWait(navegador, 10).until(lambda driver: driver.current_url != url_anterior or driver.find_elements(By.CLASS_NAME, "mensaje"))
    assert "Volvo" in navegador.page_source
    assert "actualizado correctamente" in mensaje(navegador).text


def test_editar_capacidad_invalida(navegador, base_url):
    preparar_bus(navegador, base_url)
    navegador.find_element(By.LINK_TEXT, "Editar").click()
    capacidad = navegador.find_element(By.ID, "capacidad")
    capacidad.clear()
    navegador.execute_script("arguments[0].removeAttribute('max')", capacidad)
    capacidad.send_keys("150")
    url_anterior = navegador.current_url
    navegador.find_element(By.ID, "guardar").click()
    WebDriverWait(navegador, 10).until(lambda driver: driver.current_url != url_anterior or driver.find_elements(By.CLASS_NAME, "mensaje"))
    assert "entre 1 y 100" in mensaje(navegador).text


def test_editar_placa_duplicada(navegador, base_url):
    preparar_bus(navegador, base_url)
    registrar(navegador, "B123456", "Volvo", "35")
    navegador.find_element(By.LINK_TEXT, "Editar").click()
    placa = navegador.find_element(By.ID, "placa")
    placa.clear()
    placa.send_keys("A123456")
    url_anterior = navegador.current_url
    navegador.find_element(By.ID, "guardar").click()
    WebDriverWait(navegador, 10).until(lambda driver: driver.current_url != url_anterior or driver.find_elements(By.CLASS_NAME, "mensaje"))
    assert "ya esta registrada" in mensaje(navegador).text


def test_eliminar_autobus(navegador, base_url):
    preparar_bus(navegador, base_url)
    navegador.find_element(By.CLASS_NAME, "eliminar").click()
    navegador.switch_to.alert.accept()
    assert "No hay autobuses registrados" in navegador.page_source


def test_cancelar_eliminacion(navegador, base_url):
    preparar_bus(navegador, base_url)
    navegador.find_element(By.CLASS_NAME, "eliminar").click()
    navegador.switch_to.alert.dismiss()
    assert "A123456" in navegador.page_source


def test_eliminar_registro_inexistente(navegador, base_url):
    entrar(navegador, base_url)

    estado = navegador.execute_script("""
        const peticion = new XMLHttpRequest();
        peticion.open("POST", arguments[0], false);
        peticion.send();
        return peticion.status;
    """, base_url + "/buses/999/eliminar")

    assert estado == 404




