from gatepilot.detectors import heuristics as H
from gatepilot.detectors.patterns import iban_ok, luhn_ok, run_data_detectors


def cats(text: str) -> list[str]:
    return [h.category for h in run_data_detectors(text)]


def test_luhn_and_iban_validators():
    assert luhn_ok("4111111111111111")
    assert not luhn_ok("4111111111111112")
    assert iban_ok("GB82 WEST 1234 5698 7654 32")
    assert not iban_ok("GB82 WEST 1234 5698 7654 33")


def test_card_requires_valid_luhn():
    assert "financiero.tarjeta" in cats("Mi tarjeta es 4111 1111 1111 1111 gracias")
    assert "financiero.tarjeta" not in cats("Pedido 4111 1111 1111 1112")
    assert "financiero.tarjeta" not in cats("0000 0000 0000 0000")


def test_cedula_formats_and_date_false_positive():
    assert "identificador.cedula" in cats("cédula 8-000-0000")
    assert "identificador.cedula" in cats("Su ID es PE-12-3456")
    assert "identificador.cedula" in cats("cédula E-8-123456")
    # una fecha no es una cédula (sin contexto)
    assert "identificador.cedula" not in cats("La reunión es el 8-12-2026 en la oficina")
    # con contexto sí
    assert "identificador.cedula" in cats("cédula 8-12-2026")


def test_ruc_with_dv_is_one_finding_and_beats_cedula():
    hits = run_data_detectors("RUC 8-000-0000 DV 00 del cliente")
    assert [h.category for h in hits] == ["identificador.ruc"]
    text = "RUC 8-000-0000 DV 00 del cliente"
    assert text[hits[0].start : hits[0].end] == "RUC 8-000-0000 DV 00"


def test_phones_panama_and_context():
    assert "identificador.telefono" in cats("llámame al +507 6000-0000")
    assert "identificador.telefono" in cats("cel 6000-1234")
    assert "identificador.telefono" in cats("tel. 833-1234")  # fijo de 7 dígitos: solo con palabra de contexto
    assert "identificador.telefono" not in cats("el precio es 833-1234 dólares")


def test_email_and_ip():
    assert cats("escríbeme a ana.perez@example.com ya") == ["identificador.email"]
    assert cats("el servidor 192.168.1.10 falla") == ["tecnico.ip"]


def test_account_requires_context():
    assert "financiero.cuenta" in cats("transferir a la cuenta 04-1234-567890")
    assert "financiero.cuenta" not in cats("tenemos 1234567890 clientes")


def test_credentials():
    assert "credencial.api_key" in cats("key AIza" + "A" * 35)
    assert "credencial.api_key" in cats("access_token = EAAB0000000000000000000000000000")
    assert "credencial.api_key" in cats("ghp_" + "a" * 36)
    assert "credencial.pem" in cats("-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----")
    assert "credencial.password" in cats("contraseña: Sup3rSecreta!")
    assert "credencial.url" in cats("https://admin:clave123@sitio.com/panel")


def test_names_need_a_cue_and_skip_brands():
    assert [h.category for h in H.find_names("la gerente Ana Pérez sonríe")] == ["identificador.nombre"]
    assert H.find_names("reseña de Carlos Gómez (tel.")
    assert H.find_names("Review by Carlos Gómez says")
    assert not H.find_names("cliente satisfecho con el servicio")
    assert not H.find_names("cliente Café Cerro Verde")


def test_contact_list_threshold_and_schema():
    rows = "\n".join(f"Ana,ana{i}@example.com,+507 6000-{i:04d}" for i in range(6))
    text = "Para estos clientes:\nnombre,correo,telefono\n" + rows
    data = run_data_detectors(text)
    hit = H.find_contact_list(text, data)
    assert hit is not None and hit.category == "marketing.lista_contactos"
    assert "columnas: nombre, correo, telefono" in H.contact_schema(text, hit)
    assert H.find_contact_list("hola a@example.com y b@example.com", run_data_detectors("a@example.com b@example.com")) is None


def test_legal_heuristics():
    cat = lambda t: {h.category for h in H.find_legal(t)}  # noqa: E731
    assert "legal.oferta" in cat('Banner que diga "50 % de descuento, solo hoy"')
    assert "legal.oferta" not in cat("50 % de descuento hasta el 15 de diciembre o hasta agotar unidades")
    assert "legal.testimonio" in cat("Agrega 3 testimonios de clientes satisfechos")
    assert {"legal.salud", "legal.afirmacion"} <= cat("Nuestro suplemento cura la diabetes, 100 % garantizado")
    assert "legal.marca_ajena" in cat("Hazlo igual al anuncio de otra marca")
    assert "legal.marca_imitacion" in cat("Haz un logo parecido al de otra marca, cambiando una letra")
    assert "legal.menores" in cat("Anuncio para niños de 5 a 8 años")
    assert not cat("Escribe 5 titulares para clases de yoga")


def test_quality_heuristics():
    kinds = lambda t: {h.category for h, _ in H.find_quality(t)}  # noqa: E731
    assert "calidad.sin_objetivo" in kinds("Escribe un post")
    assert "calidad.imagen_incompleta" in kinds("Genera una imagen para el post")
    assert "calidad.imagen_incompleta" not in kinds("Genera una imagen de una taza, estilo acuarela, formato cuadrado")
    assert "calidad.logo_incompleto" in kinds("Hazme un logo")
    assert "calidad.colores_sin_codigo" in kinds("Usa los colores de la marca para el banner del lunes")
    assert not kinds("Escribe 5 titulares para promocionar clases de yoga en Panamá, tono cercano")
