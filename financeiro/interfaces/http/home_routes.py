from flask import Blueprint, render_template, request

from version import get_version_full
from financeiro.application.home.use_cases import HomeUseCases
from financeiro.infrastructure.constantes import MESES, MESES_EXTENSO
from financeiro.infrastructure.repository_factory import get_db_mode, get_home_repository


def create_home_blueprint(client_factory=None):
    bp = Blueprint("home", __name__)
    use_cases = HomeUseCases(get_home_repository())

    @bp.route("/")
    def index():
        ano_param = request.args.get("ano", type=int)
        if ano_param is not None:
            ano = ano_param
            use_cases.garantir_ano_existe(ano)
            use_cases.salvar_ultimo_ano(ano)
        else:
            ano = use_cases.obter_ano_inicial()
            use_cases.garantir_ano_existe(ano)
        anos = use_cases.listar_anos(ano)
        return render_template("index.html", ano=ano, anos=anos, 
                             meses=MESES_EXTENSO, meses_abrev=MESES, db_mode=get_db_mode(),
                             versao=get_version_full())

    return bp

