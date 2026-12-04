import unittest

from copy_rules import KNOWN_ERRORS, known_errors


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

    def test_sin_cortes_totales_only_flags_a_misquote(self):
        rule = next(e for e in KNOWN_ERRORS if e["id"] == "sin-cortes-totales")
        self.assertNotIn(rule, [e for e, _ in known_errors("El programa tendría racionamientos sin cortes totales.")])
        self.assertIn(rule, [e for e, _ in known_errors("El programa tendría «sin cortes " + "totales».")])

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

    def test_asej_superseded_figures(self):
        def ids(text):
            return [e["id"] for e, _ in known_errors(text)]
        flagged = {
            "asej-calidad-82": ("Solo el 82" + ".19% de los parámetros estaban dentro de norma.",
                                "<li>Solo el 82 por " + "ciento de los parámetros cumplía la norma.</li>"),
            "asej-coliformes": ("Los coliformes totales y fecales no reportaron ning" + "ún valor dentro de norma.",
                                "La ASEJ halló 0 " + "% de coliformes dentro de norma."),
            "asej-arsenico-mercurio": ("<p>Arsénico y mercurio: dentro de norma en menos del " + "1% de las muestras.</p>",),
            "asej-extraccion": ("Según la ASEJ, el SIAPA extrajo 3" + ".29 veces el volumen autorizado.",
                                "El SIAPA extrajo más de tres " + "veces lo autorizado, según la ASEJ.",
                                "SIAPA extracted three " + "times the authorised volume, ASEJ found."),
        }
        for rule, texts in flagged.items():
            for text in texts:
                with self.subTest(rule=rule, text=text):
                    self.assertIn(rule, ids(text))
        clean = (
            "Tlajomulco: amoniaco 3" + ".29 veces el límite de la norma.",
            "La extracción fue de 3" + ".31 millones de m³ en el pozo.",
            "El 82" + "% de los hogares recibe agua; la norma NOM-127 fija los límites.",
            "Mercurio: menos del " + "1% de las muestras superó 0.001 mg/L.",
            "Según la ASEJ, 91.91% de los parámetros estuvieron dentro de norma en 2021.",
            "Extraction 3" + ".29, 3.31 and 3.44 times the authorised volume, revised to 0.840, 0.843 and 0.878.",
            "No se detectaron coliformes fecales en la muestra.",
        )
        for text in clean:
            with self.subTest(text=text):
                self.assertFalse([i for i in ids(text) if i.startswith("asej-")])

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


if __name__ == "__main__":
    unittest.main()
