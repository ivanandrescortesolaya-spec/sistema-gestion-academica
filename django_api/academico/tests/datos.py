PROFESOR = {
    "documento": "12345678901234567890",
    "nombre": "Ana Torres",
    "edad": 40,
    "codigo": 42,
    "profesion": "Ingeniera",
    "especialidad": "Desarrollo",
}
APRENDIZ = {
    "documento": "1001",
    "nombre": "Juan Pérez",
    "edad": 20,
    "telefono": "+573001234567",
    "correo": "juan@example.com",
    "direccion": "Calle 10",
}
CURSO = {
    "codigo": "PY-1",
    "nombre": "Python",
    "descripcion": "Introducción al lenguaje",
    "duracion_horas": 60,
    "modalidad": "titulada",
}
INSCRIPCION = {
    "codigo": "INS-1",
    "documento_aprendiz": APRENDIZ["documento"],
    "codigo_curso": CURSO["codigo"],
}
NOTA = {"codigo": "NOTA-1", "codigo_inscripcion": INSCRIPCION["codigo"], "nota": 3.0}
API = "/api/v1"


def preparar_inscripcion(client):
    for ruta, datos in (("aprendices", APRENDIZ), ("cursos", CURSO), ("inscripciones", INSCRIPCION)):
        response = client.post(f"{API}/{ruta}", datos, format="json")
        if response.status_code != 201:
            raise AssertionError(response.json())
