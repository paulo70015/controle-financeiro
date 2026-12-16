from financeiro.infrastructure.sqlite.anos_utils import descobrir_anos


class SQLiteHomeRepository:
    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    def get_anos(self):
        conn = self.connection_factory()
        anos_set = descobrir_anos(conn)
        conn.close()
        return anos_set

    def ensure_year_exists(self, ano: int) -> None:
        """Garante que o ano existe na tabela `anos` (idempotente)."""
        conn = self.connection_factory(auto_sync=True)
        conn.execute("INSERT OR IGNORE INTO anos(ano) VALUES(?)", (ano,))
        conn.commit()
        conn.close()

    def get_ultimo_ano(self):
        """Retorna o último ano salvo na tabela `config` ou None."""
        conn = self.connection_factory()
        try:
            row = conn.execute(
                "SELECT valor FROM config WHERE chave='ultimo_ano'"
            ).fetchone()
            if not row or row["valor"] is None:
                return None
            return int(row["valor"])
        except (ValueError, TypeError):
            return None
        finally:
            conn.close()

    def set_ultimo_ano(self, ano: int) -> None:
        """Salva o último ano selecionado na tabela `config`."""
        conn = self.connection_factory(auto_sync=True)
        try:
            conn.execute(
                "INSERT INTO config(chave,valor) VALUES('ultimo_ano',?) "
                "ON CONFLICT(chave) DO UPDATE SET valor=excluded.valor",
                (str(int(ano)),),
            )
            conn.commit()
        finally:
            conn.close()
