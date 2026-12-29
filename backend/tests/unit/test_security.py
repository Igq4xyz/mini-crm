from app.security import passwords
from app.security.limiter import BLOQUEO_SEGUNDOS, MAX_FALLOS, Limitador


def test_hash_no_contiene_la_contrasena_y_usa_sal():
    secreto = passwords.nuevo_token()
    primero, segundo = passwords.hash_password(secreto), passwords.hash_password(secreto)
    assert secreto not in primero
    assert primero != segundo
    assert passwords.verificar(secreto, primero)
    assert not passwords.verificar(secreto + "x", primero)


def test_limitador_bloquea_y_libera():
    ahora = [0.0]
    limitador = Limitador(reloj=lambda: ahora[0])
    assert all(limitador.intentar("a") for _ in range(MAX_FALLOS))
    assert not limitador.intentar("a")
    assert limitador.intentar("b")
    ahora[0] += BLOQUEO_SEGUNDOS
    assert limitador.intentar("a")


def test_acierto_reinicia_el_contador():
    limitador = Limitador()
    for _ in range(MAX_FALLOS):
        limitador.intentar("a")
    limitador.acierto("a")
    assert limitador.intentar("a")
