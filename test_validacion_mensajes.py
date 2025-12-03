# tests/unit/test_validacion_mensajes.py
from server2 import validar_mensaje


def test_mensaje_valido_simple():
    assert validar_mensaje("hola") is True


def test_mensaje_vacio_es_invalido():
    assert validar_mensaje("") is False


def test_mensaje_espacios_solo_es_invalido():
    assert validar_mensaje("   ") is False


def test_mensaje_muy_largo_es_invalido():
    mensaje_largo = "a" * 500
    assert validar_mensaje(mensaje_largo) is False


def test_mensaje_en_limite_200_caracteres_es_valido():
    mensaje = "a" * 200
    assert validar_mensaje(mensaje) is True


def test_mensaje_supera_limite_200_caracteres_es_invalido():
    mensaje = "a" * 201
    assert validar_mensaje(mensaje) is False
