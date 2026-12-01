from __future__ import annotations

import unittest
from pathlib import Path

import numpy as np

import config as C
import dataprep as D
from audit_muestras import comparar_trazas
from goose_lib import GooseDecodeError, _read_len, ied_from_reference
from metrics import matriz_confusion, reporte_completo
from paper_reproduction import filtrar_trazas
from parse_goose import verificar_st_sq
from provenance import safe_output_dir, safe_run_id


class GooseLibTests(unittest.TestCase):
    def test_ied_requiere_identidad_valida(self):
        self.assertEqual(ied_from_reference("LIED10CTRL/LLN0"), "LIED10")
        self.assertEqual(ied_from_reference("UFIEDPROT/LLN0"), "UFIED")
        self.assertIsNone(ied_from_reference("generic IED reference"))

    def test_longitud_ber_invalida(self):
        with self.assertRaises(GooseDecodeError):
            _read_len(b"\x85\x00\x00\x00\x00\x00", 0)


class AuditTests(unittest.TestCase):
    def test_distingue_insercion_sustitucion_y_eliminacion(self):
        base = [("a",), ("b",), ("c",)]
        ins = comparar_trazas([("a",), ("x",), ("b",), ("c",)], base)
        rep = comparar_trazas([("a",), ("x",), ("c",)], base)
        delete = comparar_trazas([("a",), ("c",)], base)
        self.assertEqual(ins["operaciones"][0]["tipo"], "insercion")
        self.assertEqual(rep["operaciones"][0]["tipo"], "sustitucion")
        self.assertEqual(delete["operaciones"][0]["tipo"], "eliminacion")
        self.assertFalse(ins["identica"])
        self.assertTrue(comparar_trazas(base, base)["identica"])


class DataPrepTests(unittest.TestCase):
    def test_ventaneo_reporta_traza_corta_tambien_con_stride(self):
        X = [np.zeros((5, C.N_FEATURES)), np.zeros((3, C.N_FEATURES))]
        meta = [
            {"scenario": "s1", "ied": "I1", "class_id": 0, "class": "Normal"},
            {"scenario": "s2", "ied": "I2", "class_id": 1,
             "class": "Disturbance"},
        ]
        Xw, _, _, _, descartes = D.hacer_ventanas(X, meta, 4, 0, 1)
        self.assertEqual(Xw.shape, (2, 4, C.N_FEATURES))
        self.assertEqual(descartes, [("s2", "I2", 3)])

    def test_split_por_escenario_no_solapa(self):
        y = np.array([0, 0, 1, 1, 2, 2])
        grupos = np.array(["n1", "n2", "d1", "d2", "a1", "a2"])
        mtr, mva, tr, va = D.split_por_escenario(y, grupos, .2, 42)
        self.assertFalse(set(tr) & set(va))
        self.assertTrue(mtr.any() and mva.any())
        self.assertEqual(set(y[mva]), {0, 1, 2})

    def test_bloques_temporales_descartan_ventanas_que_cruzan(self):
        starts = list(range(0, 1101, 100))
        grupos = np.array(["solo"] * len(starts))
        y = np.zeros(len(starts), dtype=int)
        info = [{"start": s} for s in starts]
        keep, nuevos = D.particionar_en_bloques(grupos, info, y, 2, 700)
        conservadas = [(info[i]["start"], nuevos[i])
                       for i in range(len(info)) if keep[i]]
        b0 = [s for s, g in conservadas if g.endswith("#b0")]
        b1 = [s for s, g in conservadas if g.endswith("#b1")]
        self.assertTrue(b0 and b1)
        self.assertLessEqual(max(b0) + 700, min(b1))

    def test_scaler_rechaza_no_finitos(self):
        X = np.zeros((2, 3, C.N_FEATURES), dtype=float)
        X[0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            D.Scaler().fit(X)


class ParsingTests(unittest.TestCase):
    def test_st_sq_se_verifica_por_bloque(self):
        filas = [
            {"gocbRef": "A", "stNum": 1, "sqNum": 0},
            {"gocbRef": "B", "stNum": 100, "sqNum": 999},
            {"gocbRef": "A", "stNum": 1, "sqNum": 1},
            {"gocbRef": "B", "stNum": 100, "sqNum": 1000},
        ]
        rep = verificar_st_sq(filas)
        self.assertEqual(rep["stNum_retrocede"], 0)
        self.assertEqual(rep["sqNum_retrocede"], 0)
        self.assertEqual(set(rep["por_bloque"]), {"A", "B"})


class MetricsTests(unittest.TestCase):
    def test_metricas_validas(self):
        cm = matriz_confusion([0, 1, 2], [0, 1, 2])
        self.assertTrue(np.array_equal(cm, np.eye(3, dtype=int)))
        rep = reporte_completo([0, 1, 2], [0, 1, 2], mostrar=False)
        self.assertEqual(rep["accuracy"], 1.0)

    def test_rechaza_longitudes_y_etiquetas_invalidas(self):
        with self.assertRaises(ValueError):
            matriz_confusion([0, 1], [0])
        with self.assertRaises(ValueError):
            matriz_confusion([-1], [0])


class PaperSelectionTests(unittest.TestCase):
    @staticmethod
    def manifest_sintetico():
        trazas = []
        for ied in C.TABLE_II_IEDS["Normal"]:
            for scenario in ("Normal/N1", "Normal/N2"):
                trazas.append({"class": "Normal", "scenario": scenario, "ied": ied})
        for ied in C.TABLE_II_IEDS["Disturbance"]:
            for scenario in ("Disturbance/D1", "Disturbance/D2", "Disturbance/D3"):
                trazas.append({"class": "Disturbance", "scenario": scenario, "ied": ied})
        escenarios = [
            "Data Manipulation (DM)/AS1", "Data Manipulation (DM)/AS2",
            "Data Manipulation (DM)/AS3", "Message Suppression (MS)/AS1",
            "Message Suppression (MS)/AS2", "Message Suppression (MS)/AS3",
            "Message Suppression (MS)/AS4",
        ]
        for suf in escenarios:
            for ied in C.PARSE_IEDS["Attack"]:
                trazas.append({"class": "Attack", "scenario": f"Attack/{suf}",
                               "ied": ied})
        return {"trazas": trazas}

    def test_reconstrucciones_tienen_conteos_documentados(self):
        manifest = self.manifest_sintetico()
        self.assertEqual(len(filtrar_trazas(manifest, "full")), 34)
        self.assertEqual(len(filtrar_trazas(manifest, "documented")), 28)
        self.assertEqual(len(filtrar_trazas(manifest, "minimal")), 24)
        ataques = [t for t in manifest["trazas"] if t["class"] == "Attack"]
        evidencia = {(t["scenario"], t["ied"]): [1] for t in ataques[:9]}
        self.assertEqual(len(filtrar_trazas(manifest, "paper29", evidencia)), 29)


class ProvenanceTests(unittest.TestCase):
    def test_run_id_no_escapa(self):
        self.assertEqual(safe_run_id("modelo-01.ok"), "modelo-01.ok")
        for value in ("../fuera", "C:/fuera", "", "a" * 121):
            with self.assertRaises(ValueError):
                safe_run_id(value)
        out = safe_output_dir(Path.cwd(), "run_1")
        self.assertEqual(out.parent, Path.cwd().resolve())


if __name__ == "__main__":
    unittest.main()
