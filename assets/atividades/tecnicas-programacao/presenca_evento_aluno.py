"""Estudo de caso de POO: registro de presença com Tkinter e SQLite."""

from contextlib import closing
import sqlite3
import tkinter as tk
from tkinter import messagebox


class Presenca:
    """Representa uma presença e valida os dados na criação do objeto."""

    def __init__(self, participante, origem, identificador=None):
        self._participante = participante.strip()
        self._origem = origem.strip()
        self._identificador = identificador

        if not self._participante or not self._origem:
            raise ValueError("Preencha o nome do participante e a origem/turma.")

    @property
    def participante(self):
        return self._participante

    @property
    def origem(self):
        return self._origem

    def __str__(self):
        descricao = f"{self.participante} ({self.origem})"
        if self._identificador is None:
            return descricao
        return f"[{self._identificador}] {descricao}"


class RepositorioPresencas:
    """Guarda e recupera objetos Presenca em um banco SQLite."""

    def __init__(self, caminho_banco="presencas.db"):
        self._caminho_banco = caminho_banco
        with closing(sqlite3.connect(self._caminho_banco)) as conexao:
            conexao.execute("""
                CREATE TABLE IF NOT EXISTS presencas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    participante TEXT NOT NULL,
                    origem TEXT NOT NULL
                )
            """)
            conexao.commit()

    def salvar(self, presenca):
        with closing(sqlite3.connect(self._caminho_banco)) as conexao:
            conexao.execute(
                "INSERT INTO presencas (participante, origem) VALUES (?, ?)",
                (presenca.participante, presenca.origem),
            )
            conexao.commit()

    def listar(self):
        with closing(sqlite3.connect(self._caminho_banco)) as conexao:
            registros = conexao.execute(
                "SELECT id, participante, origem FROM presencas ORDER BY id DESC"
            ).fetchall()

        return [
            Presenca(participante, origem, identificador)
            for identificador, participante, origem in registros
        ]


class JanelaPresencas(tk.Tk):
    """Mostra o formulário e usa o repositório para atualizar a lista."""

    def __init__(self, repositorio):
        super().__init__()
        self._repositorio = repositorio
        self.title("Presença no Evento - Tkinter + SQLite")
        self.geometry("410x360")
        self.configure(bg="#E0F7FA")

        self._entrada_participante = self._criar_campo("Participante:", (15, 2))
        self._entrada_origem = self._criar_campo("Turma / Curso / E-mail:", (8, 2))

        tk.Button(
            self,
            text="Confirmar Presença",
            command=self._registrar,
            bg="#00838F",
            fg="white",
            width=20,
        ).pack(pady=12)

        self._lista = tk.Listbox(self, width=48, height=9, font=("Arial", 9))
        self._lista.pack(padx=30, pady=(0, 12))
        self._atualizar_lista()
        self._entrada_participante.focus_set()

    def _criar_campo(self, rotulo, margem):
        tk.Label(
            self, text=rotulo, font=("Arial", 10, "bold"), bg="#E0F7FA", fg="#006064"
        ).pack(anchor="w", padx=30, pady=margem)
        entrada = tk.Entry(self, width=42, font=("Arial", 10))
        entrada.pack(padx=30, pady=2)
        return entrada

    def _registrar(self):
        try:
            presenca = Presenca(self._entrada_participante.get(), self._entrada_origem.get())
        except ValueError as erro:
            messagebox.showwarning("Atenção", str(erro), parent=self)
            return

        try:
            self._repositorio.salvar(presenca)
        except sqlite3.Error:
            messagebox.showerror("Erro no banco", "Não foi possível salvar a presença.", parent=self)
            return

        self._entrada_participante.delete(0, tk.END)
        self._entrada_origem.delete(0, tk.END)
        self._entrada_participante.focus_set()
        try:
            self._atualizar_lista()
        except sqlite3.Error:
            messagebox.showwarning(
                "Lista indisponível",
                "A presença foi salva. Reabra a janela para atualizar a lista.",
                parent=self,
            )

    def _atualizar_lista(self):
        presencas = self._repositorio.listar()
        self._lista.delete(0, tk.END)
        for presenca in presencas:
            self._lista.insert(tk.END, str(presenca))


def main():
    repositorio = RepositorioPresencas()
    janela = JanelaPresencas(repositorio)
    janela.mainloop()


if __name__ == "__main__":
    main()
