import re
import unicodedata
import unittest

from copy_rules import KNOWN_ERRORS, fold, known_errors, source_span


class KnownErrors(unittest.TestCase):
    def test_examples(self):
        for e in KNOWN_ERRORS:
            with self.subTest(e["id"]):
                self.assertIn(e, [k for k, _ in known_errors(e["bad"])], "misses its bad example")
                self.assertNotIn(e, [k for k, _ in known_errors(e["good"])], "flags its good example")

    def test_promise_date_noun_and_registry_discussion(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "bot-promise-date")
        date = "14 de " + "octubre"
        for text in (
            f"La promesa del {date} fue «por máximo un día».",
            f"Registro de correcciones: la promesa del {date} era incorrecta.",
        ):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])

    def test_the_monthly_fee_is_not_a_price_per_cubic_metre(self):
        """The first pattern flagged two right sentences and missed four wrong ones (a reader, 22 Dec 2026)."""
        rule, fee = next(e for e in KNOWN_ERRORS if e["id"] == "siapa-cuota-por-m3"), "83" + ".67"
        for text in (f"La tarifa mensual del SIAPA es de {fee} pesos por metro cúbico.", f"La cuota es de ${fee} por m³.",
                     f"Cada metro cúbico cuesta {fee} pesos.", f"{fee} pesos por m<sup>3</sup>", f"{fee} pesos per cubic meter"):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])
        for text in (f"El recibo parte de {fee} pesos, y cada metro cúbico extra cuesta 19.91.",
                     f"Un hogar paga {fee} pesos al mes, y por cada metro cúbico adicional 19.91.",
                     f"{fee} pesos es la cuota mensual, no el precio del metro cúbico."):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text)])

    def test_day_counter_and_the_54_percent(self):
        """The first patterns missed these forms and flagged two right sentences (a reader, 31 Dec 2026)."""
        dia, caudal = (next(e for e in KNOWN_ERRORS if e["id"] == i) for i in ("dia-n-de-168", "54-del-gobierno"))
        total, parte = "16" + "8", "54" + "%"
        for rule, text in ((dia, f"Día ${{day}} de los {total}"), (dia, f"78 de {total} días"), (dia, f"'Día ' + n + ' de {total}'"),
                           (caudal, f"El {parte} del caudal se recuperó, según el gobierno."),
                           (caudal, f"Jalisco recupera {parte} del caudal perdido, dice el gobernador.")):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])
        for rule, text in ((dia, f"Guadalajara: {total} colonias"), (caudal, f"El SIAPA dice que {parte} de las muestras de Las Pintas pasan."),
                           (caudal, f"El SIAPA reporta {parte} menos litros.")):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text)])

    def test_the_bill_s_figure_for_the_aqueduct(self):
        """Both old forms on /noticias, without IVA or the ceiling (31 Dec 2026); an estimate alone passes."""
        rule, obra = next(e for e in KNOWN_ERRORS if e["id"] == "acueducto-11922-sin-iva"), "11 mil " + "922"
        self.assertIn(rule, [e for e, _ in known_errors(f"la iniciativa, según UDG TV, de {obra} millones.")])
        for text in (f"La iniciativa estima la obra en {obra} millones de pesos, sin IVA, y pide autorizar hasta esa cantidad.",
                     f"El Congreso recibió la iniciativa, con un monto estimado de {obra} millones de pesos."):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text)])

    def test_the_promises_exige_and_pipas_fixes(self):
        """Forms of the lines corrected on 31 Dec 2026, next to right sentences with the same words."""
        rio, agua, caro, zonas, bot, muestras = (next(e for e in KNOWN_ERRORS if e["id"] == i) for i in (
            "rio-las-pintas", "acueducto-misma-agua", "acueducto-mas-caro-que-el-rio", "cambio-de-calendario-se-informa",
            "whatsapp-del-siapa", "muestras-siapa-706"))
        pintas, misma, afectadas, dudas = "Las " + "Pintas", "la misma " + "agua", "zonas " + "afectadas", "para " + "dudas"
        wa = "SIAPA" + "BOT"
        for rule, text in ((rio, f"Saneen el río {pintas}."), (rio, f"los ríos Santiago y {pintas}"), (rio, f"los ríos {pintas} y Santiago"),
                           (agua, f"Un tubo nuevo traería {misma}."), (agua, f"L{misma[1:]} llegaría por el acueducto."),
                           (caro, "El acueducto sale más caro que " + "la estrategia del río."),
                           (caro, "El acueducto cuesta más que " + "toda la estrategia."),
                           (zonas, f"Si cambia el calendario, se avisa a las {afectadas}."),
                           (bot, f"{wa}, por WhatsApp, {dudas}"), (bot, f"{wa} ({dudas[5:]})"),
                           (muestras, "De 706 " + "muestras, 345 salieron fuera del límite.")):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])
        for rule, text in ((rio, f"el río Santiago y el canal {pintas}"), (rio, f"La presa de {pintas} y el río Santiago"),
                           (agua, f"«Pasando un par de semanas se tienen que limpiar las líneas con esta misma " + "agua»."),
                           (agua, f"El acueducto no trae {misma} que {pintas}."), (agua, f"No es {misma} la del acueducto."),
                           (agua, f"La tubería rota dejó a la colonia con {misma} sucia."),
                           (zonas, f"El municipio lleva 840 mil litros diarios a {afectadas}."),
                           (zonas, f"Si cambia el calendario, no se avisa a las {afectadas}."),
                           (bot, f"Pide tu pipa por WhatsApp con {wa}."), (bot, f"{wa} ya no es solo {dudas}."),
                           (bot, f"{wa}, {dudas}, reportes y pipas."), (muestras, "345 de 710 muestras")):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text)])

    def test_rotation_end_passes_contract_dates_only(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "rotation-end")
        date = "31 de marzo de " + "2027"
        for text in (f"El contrato vence el {date}.", "15 of 37 contracts, all ending by 31 Mar " + "2027."):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text)])
        for text in (f"La rotación termina el {date}.", f"Por un contratiempo, la rotación termina el {date}.",
                     f"Hay que contratar pipas: la rotación termina el {date}.", "Contractors say it ends March 31, " + "2027."):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])

    def test_rotation_end_passes_works_that_end_on_the_date(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "rotation-end")
        date, en = "31 de marzo de " + "2027", "31 March " + "2027"
        for text in (f"$155,293,973.04 whose works end on 30 and {en} [G074, G075].", f"Las obras terminan el {date}.",
                     "La obra concluye el 31/03/" + "2027.", f"Two works finishing by {en}."):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text)])
        for text in (f"The rotation works until {en}.", f"Por las maniobras, la rotación termina el {date}.",
                     f"It works: the rotation ends {en}.", f"Los cortes por obras terminan el {date}.",
                     f"Las obras y el racionamiento terminan el {date}.", f"El tandeo sigue mientras haya obras, hasta el {date}.",
                     f"The works end with the cuts, on {en}.", f"SIAPA terminará el programa el {date}, tras las obras.",
                     f"El esquema de suspensiones del servicio dura hasta el {date} por las obras.",
                     f"Sin agua por obras, hasta el {date}.", f"El desabasto programado, por obras, termina el {date}.",
                     f"Calendario de obras de SIAPA: termina el {date}.", f"SIAPA's schedule ends {en}, when the works end.",
                     f"SIAPA cortará el agua hasta el {date}, por obras.", f"Las obras terminan el {date} y el agua vuelve.",
                     f"Las obras terminan el {date}; hasta entonces, horarios por sector.",
                     f"Las obras terminan el 31 de mayo y la rotación el {date}.",
                     f"Las obras terminan el {date} y con ellas el programa.",
                     f"Las obras terminan el {date}; para entonces, se da por terminado el esquema.",
                     f"Las obras terminan el {date}, fin de las interrupciones.",
                     f"Las obras terminan el {date}, cuando acaban las restricciones.",
                     f"Las obras terminan el {date} y todo vuelve a la normalidad.",
                     f"Works end {en}, so the outages stop.", f"The works end on {en}, and the plan ends with them."):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])
        # Each word of the guard, beside a works line that passes on its own.
        for extra in ("SIAPA", "la rotación", "the rotation", "los cortes", "cortarán", "the cuts", "el racionamiento",
                      "rationing", "el tandeo", "la suspensión", "el desabasto", "las interrupciones", "outages",
                      "las restricciones", "el servicio", "service", "la normalidad", "el agua", "water", "el calendario",
                      "the schedule", "los horarios", "el programa", "the program", "el plan", "planes", "plans", "el esquema"):
            with self.subTest(extra=extra):
                self.assertIn(rule, [e for e, _ in known_errors(f"Las obras terminan el {date}; {extra}.")])

    def test_sin_cortes_totales_only_flags_a_misquote(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "sin-cortes-totales")
        self.assertNotIn(rule, [e for e, _ in known_errors("El programa tendría racionamientos sin cortes totales.")])
        self.assertIn(rule, [e for e, _ in known_errors("El programa tendría «sin cortes " + "totales».")])

    def test_dos_a_tres_needs_the_page_change(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "dos-a-tres-sin-el-cambio")
        dos, promesa = "de 2 a 3 " + "racionamientos", "«por máximo un día» y que «no serán cortes totales»"
        W = "https://web.archive.org/web/20261017060936/https://rotaciondeserviciosiapa.jalisco.gob.mx/"
        cuatro = "desde el 3 de noviembre, su calendario marca cuatro días " + "a las zonas 1, 2, 4 y 5"
        for text in (  # /, /reportes, /mapa and /avisos until 7 Dec 2026
            f"<blockquote>«Cada zona tendrá {dos} por semana <mark>por máximo un día</mark>»</blockquote>",
            f"La página de la rotación, a nombre del Gobierno de Jalisco, promete {dos} por semana {promesa}.",
            f"El Gobierno de Jalisco prometió {dos} por semana {promesa}; {cuatro}.",
            "La página de la rotación promete de 2-3 " + "racionamientos por semana.",
            "El Gobierno de Jalisco prometió de dos a tres " + "cortes por semana.",
            "La página de la rotación dice que cada zona tendrá de 2  a 3 " + "racionamientos.",
            "La página de la rotación decía y dice: de 2 a 3 " + "racionamientos.",
            f"La página de la rotación promete {dos} por semana; hay quienes pasan de 3 a 4 días sin agua.",
            f"La página de la rotación promete {dos} por semana (26 nov).",
            f"Según la captura del 26 de noviembre, la página promete {dos} por semana.",
        ):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])
        for text in (
            f"En octubre, el Gobierno de Jalisco prometió {dos} por semana {promesa}; {cuatro}, y al 7 de diciembre la página de la rotación dice «de 3 a 4 racionamientos».",
            f"Al 7 de diciembre, la página de la rotación promete de 3 a 4 racionamientos por semana {promesa}; en octubre decía de 2 a 3, y {cuatro}.",
            f"Según la captura del 3 de noviembre, la página prometía {dos} por semana.",
            f'ok("Cada zona tendrá {dos} por semana por máximo un día" in CAP02, "b05: «2 a 3 ' + 'racionamientos por semana» en la captura del 2 nov")',
            f'Fuente: la página de la rotación, revisada el 7 de diciembre. En octubre <a href="{W}" rel="noopener">decía «{dos}»</a>.',
            f"| b05 | «Cada zona tendrá {dos} por semana por máximo un día» (2 nov) | The page promised this |",
        ):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text)])

    def test_siapa_table_nondelivery_variants(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "siapa-numeros-no-entregados")
        for text in (
            "El SIAPA no ha entregado los " + "números.",
            "Su tabla no se ha " + "entregado.",
            "La tabla de valores: No " + "entregada.",
        ):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text)])
        self.assertNotIn(rule, [e for e, _ in known_errors("El oficio no incluye la tabla de valores.")])

    def test_lagos_plant_count_variants(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "lagos-mas-de-una-planta")
        place = "La" + "gos"
        for text in (
            "Nestlé tiene más de una planta en {L} de Moreno.",
            "En {L} de Moreno, Nestlé tiene dos plantas.",
            "Nestlé tiene en {L} de Moreno más de una planta.",
            "Nestlé opera dos fábricas en {L}.",
            "las dos plantas de Nestlé en {L} de Moreno",
            "Las plantas de Nestlé en {L} tienen dos pozos.",
            "El registro no dice qué planta usa esos pozos, y en el RETC hay más de un establecimiento de Nestlé en {L} de Moreno.",
            "Nestlé tiene más de una planta en {L} de Moreno, según el RETC.",
            "El registro no dice qué planta usa esos pozos (en {L} de Moreno hay más de una de Nestlé). En {L} de Moreno, el RETC registra dos establecimientos.",
            "{L} de Moreno alberga tres plantas de Nestlé.",
            "Nestlé tiene en {L} de Moreno más de una de sus plantas.",
            '    "Qué planta usa los 3 pozos de {L} de Moreno: ahí hay más de una",',
            "<li>En {L} de Moreno, Nestlé tiene dos</li>",
        ):
            with self.subTest(text=text):
                self.assertIn(rule, [e for e, _ in known_errors(text.format(L=place))])
        for text in (
            "Nestlé tiene dos plantas en Ocotlán y una en {L} de Moreno.",
            "En {L} de Moreno hay dos pozos de Nestlé.",
            "La planta de Nestlé en {L} tiene dos pozos.",
            "Nestlé tiene tres pozos en {L} de Moreno.",
            "En {L} de Moreno, el RETC registra dos establecimientos de Nestlé en 2008 y en 2012 y uno en 2023 y 2024.",
            "Ya lo dijimos: «en {L} de Moreno hay más de una de Nestlé» no tenía fuente.",
            "En {L} de Moreno hay dos plantas potabilizadoras.",
        ):
            with self.subTest(text=text):
                self.assertNotIn(rule, [e for e, _ in known_errors(text.format(L=place))])


class SourceSpan(unittest.TestCase):
    # Characters that fold to more than one (ß, ﬁ, ½, ǅ, ŉ), to one from two (a decomposed accent),
    # or by case rules with exceptions (İ, final ς, ẞ).
    TRICKY = ("Ñandú Straße ﬁn İzmir ΣΑΣ ς ǰ ŉ ᾼ ½ ① ǅ ẞ ﬀ 한 e\N{COMBINING ACUTE ACCENT} "
              "a\N{COMBINING DIAERESIS}\N{COMBINING ACUTE ACCENT}\N{IDEOGRAPHIC SPACE}x")

    def test_fold_works_one_character_at_a_time(self):
        # source_span() relies on it.
        for s in (self.TRICKY, unicodedata.normalize("NFD", self.TRICKY), unicodedata.normalize("NFKC", self.TRICKY)):
            with self.subTest(form=s[:12]):
                self.assertEqual(fold(s), "".join(fold(c) for c in s))

    def test_maps_a_match_back_to_its_source(self):
        nfd = unicodedata.normalize("NFD", "Lo terminó.")
        for line, found, source in (
            ("Straße", "ss", "ß"),
            ("Straße", "se", "ße"),  # starts inside a character's fold
            ("    Gran Ñandú.", "nandu", "Ñandú"),
            (nfd, "termino", nfd[3:-1]),  # an accent that folds away stays with its letter
            ("½ de ①", "1\N{FRACTION SLASH}2 de 1", "½ de ①"),
            ("ﬁn " * 30 + "y 31 de marzo", "31 de marzo", "31 de marzo"),
            ("plain ascii", "ascii", "ascii"),
        ):
            with self.subTest(line=line[:20], found=found):
                m = re.search(re.escape(found), fold(line))
                a, b = source_span(line, m.start(), m.end())
                self.assertEqual(line[a:b], source)
        self.assertEqual(source_span("Straße", 7, 7), (6, 6))  # an empty match at the end


if __name__ == "__main__":
    unittest.main()
