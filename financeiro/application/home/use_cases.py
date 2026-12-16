import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class HomeUseCases:
    def __init__(self, repository):
        self.repository = repository

    def listar_anos(self, ano_atual=None):
        anos = self.repository.get_anos()
        if not anos:
            anos.add(datetime.now().year)
        if ano_atual:
            anos.add(ano_atual)
        return sorted(anos, reverse=True)

    def garantir_ano_existe(self, ano: int) -> None:
        """Persiste o ano na tabela `anos` se ainda não existir (best-effort)."""
        try:
            self.repository.ensure_year_exists(ano)
        except Exception as e:
            logger.warning("Falha ao garantir ano %s: %s", ano, e)

    def obter_ano_inicial(self) -> int:
        """Retorna o último ano salvo se ainda existir na base; senão, o ano atual."""
        try:
            ultimo_ano = self.repository.get_ultimo_ano()
            if ultimo_ano is not None:
                anos = self.repository.get_anos()
                if ultimo_ano in anos:
                    return ultimo_ano
        except Exception as e:
            logger.warning("Falha ao obter último ano salvo: %s", e)
        return datetime.now().year

    def salvar_ultimo_ano(self, ano: int) -> None:
        """Persiste o último ano acessado em `config` (best-effort)."""
        try:
            self.repository.set_ultimo_ano(ano)
        except Exception as e:
            logger.warning("Falha ao salvar último ano %s: %s", ano, e)

