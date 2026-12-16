# Testes unitários das regras que não precisam da base de dados.
# Correr com a aplicação ligada:  docker compose exec app python -m unittest discover testes -v
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import logica as L


class TestFormatos(unittest.TestCase):
    def test_codigo_do_incidente(self):
        self.assertEqual(L.codigo(6), "INC-0006")

    def test_username(self):
        self.assertEqual(L.username(2), "U002")

    def test_datas(self):
        self.assertEqual(L.data_curta("2026-12-14 09:30"), "14/12 09:30")
        self.assertEqual(L.data_longa("2026-12-14 09:30"), "14/12/2026 09:30")
        self.assertEqual(L.data_curta(""), "")


class TestOrdenacao(unittest.TestCase):
    def test_alta_primeiro_e_resolvidos_no_fim(self):
        lista = [
            {"id": 1, "estado": "Resolvido", "prioridade": "Alta", "data_hora_registo": "2026-12-01 10:00"},
            {"id": 2, "estado": "Aberto", "prioridade": "Baixa", "data_hora_registo": "2026-12-01 09:00"},
            {"id": 3, "estado": "Em curso", "prioridade": "Alta", "data_hora_registo": "2026-12-02 09:00"},
        ]
        ordem = [i["id"] for i in L.por_prioridade(lista)]
        self.assertEqual(ordem, [3, 2, 1])

    def test_contar_estados(self):
        lista = [{"estado": "Aberto"}, {"estado": "Aberto"}, {"estado": "Resolvido"}]
        self.assertEqual(L.contar_estados(lista), {"Aberto": 2, "Em curso": 0, "Resolvido": 1})


class TestContas(unittest.TestCase):
    def test_palavra_passe_curta(self):
        with self.assertRaises(L.ErroRegra):
            L._validar_palavra_passe("123", "123")

    def test_palavras_passe_diferentes(self):
        with self.assertRaises(L.ErroRegra):
            L._validar_palavra_passe("abcd1234", "abcd9999")

    def test_palavra_passe_valida(self):
        L._validar_palavra_passe("abcd1234", "abcd1234")

    def test_conta_sem_nome(self):
        with self.assertRaises(L.ErroRegra):
            L._validar_conta("", "ana@empresa.pt", "Colaborador")

    def test_email_invalido(self):
        with self.assertRaises(L.ErroRegra):
            L._validar_conta("Ana Silva", "ana.empresa.pt", "Colaborador")

    def test_perfil_invalido(self):
        with self.assertRaises(L.ErroRegra):
            L._validar_conta("Ana Silva", "ana@empresa.pt", "Chefe")


if __name__ == "__main__":
    unittest.main()
