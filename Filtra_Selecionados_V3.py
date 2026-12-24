import math
import os
from collections import namedtuple

from qgis.PyQt.QtCore import QLocale, QMetaType, QT_VERSION_STR, QVariant
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QMenu, QMessageBox, QToolButton
from qgis.core import (
    Qgis, QgsApplication, QgsExpression, QgsFeatureRequest, QgsField, QgsMessageLog, QgsProject,
    QgsVectorDataProvider, QgsVectorLayer
)

if QT_VERSION_STR.startswith('5.'):
    from qgis.PyQt.QtWidgets import QAction
    TIPO_INT = QVariant.Int
    TIPOS_INTEIROS = (QVariant.Int, QVariant.UInt, QVariant.LongLong, QVariant.ULongLong)
    TIPO_DOUBLE = QVariant.Double
    TIPO_TEXTO = QVariant.String
else:
    from qgis.PyQt.QtGui import QAction
    TIPO_INT = QMetaType.Type.Int
    TIPOS_INTEIROS = (QMetaType.Type.Int, QMetaType.Type.UInt, QMetaType.Type.LongLong, QMetaType.Type.ULongLong)
    TIPO_DOUBLE = QMetaType.Type.Double
    TIPO_TEXTO = QMetaType.Type.QString

CAMPO_AUXILIAR = 'id_row_nr'
LIMITE_WFS = 20
PROVEDORES_BANCO = ('postgres', 'oracle', 'mssql', 'mysql', 'spatialite', 'hana')
PROVEDORES_WFS = ('wfs', 'oapif')

PRIORIDADES = (
    (('fid', 'id', 'objectid'), TIPOS_INTEIROS),
    (('cod', 'co'), TIPOS_INTEIROS),
    (('id', 'cod', 'co', 'nome', 'no'), (TIPO_TEXTO,)),
    ((), TIPOS_INTEIROS),
    ((), (TIPO_TEXTO,)),
    ((), (TIPO_DOUBLE,)),
)

Passo = namedtuple('Passo', 'filtro base condicao')
Condicao = namedtuple('Condicao', 'campo valores invertida')
HISTORICO = {}
DESFEITOS = {}

TRADUCOES = {
    "Filter Selected": "Filtra Selecionados",
    "Back to previous filter": "Voltar ao filtro anterior",
    "Redo filter": "Retomar filtro",
    "Invert filter": "Inverter filtro",
    "Remove filter": "Remover filtro",
    "There is no previous filter": "Não há filtro anterior",
    "There is no filter to redo": "Não há filtro para retomar",
    "The layer has no filter": "A camada não tem filtro",
    "Filter the selected features before inverting": "Filtre as feições selecionadas antes de inverter",
    "Filter restored": "Filtro anterior restaurado",
    "Filter redone": "Filtro retomado",
    "Filter inverted": "Filtro invertido",
    "Filter removed": "Filtro removido",
    "Visible features: ": "Feições visíveis: ",
    "Select a valid vector layer": "Selecione uma camada vetorial válida",
    "No features selected": "Nenhuma feição selecionada",
    "Save or cancel the layer edits before filtering": "Salve ou cancele a edição da camada antes de filtrar",
    "This layer does not support filters": "Esta camada não aceita filtros",
    "Filter cancelled by user": "Filtro cancelado pelo usuário",
    "No field with unique values found": "Nenhum campo com valores únicos encontrado",
    "The filter was not accepted by the layer": "O filtro não foi aceito pela camada",
    "Failed to create auxiliary field": "Falha ao criar campo auxiliar",
    "Error during filtering: ": "Erro durante a filtragem: ",
    "Layer: ": "Camada: ",
    "Filtered features: ": "Feições filtradas: ",
    "Field used: ": "Campo utilizado: ",
    "Large number of selected features in WFS layer": "Grande número de feições selecionadas na camada WFS",
    "{n} selected features can result in excessively long URLs, affecting the visualization of the layer in QGIS.\n\n"
    "It is recommended to save the layer locally to apply filters to a large number of features.\n\n"
    "Do you want to proceed anyway?":
        "{n} feições selecionadas podem resultar em URLs excessivamente longas, comprometendo a visualização da "
        "camada no QGIS.\n\n"
        "Recomenda-se salvar a camada localmente para aplicar filtros em um grande número de feições.\n\n"
        "Deseja prosseguir mesmo assim?",
    "Create auxiliary field?": "Criar campo auxiliar?",
    "The layer \"{layer}\" has no field with unique values to filter by.\n\n"
    "Do you want to create the field \"{field}\" with sequential numbers? This permanently changes the layer data.":
        "A camada \"{layer}\" não tem um campo com valores únicos para o filtro.\n\n"
        "Deseja criar o campo \"{field}\" com números sequenciais? Isso altera os dados da camada de forma permanente.",
    "The layer \"{layer}\" has no field with unique values to filter by.\n\n"
    "Do you want to renumber the existing field \"{field}\"? This replaces its current values.":
        "A camada \"{layer}\" não tem um campo com valores únicos para o filtro.\n\n"
        "Deseja renumerar o campo \"{field}\", que já existe? Isso substitui os valores atuais.",
}


class ErroFiltro(Exception):
    pass


def traduzir(texto):
    if QLocale().name().startswith('pt'):
        return TRADUCOES.get(texto, texto)
    return texto


def exibir_mensagem(iface, mensagem, nivel):
    iface.messageBar().pushMessage(traduzir("Filter Selected"), mensagem, nivel, 4)


def confirmar(iface, titulo, texto):
    resposta = QMessageBox.question(
        iface.mainWindow(), titulo, texto,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No
    )
    return resposta == QMessageBox.StandardButton.Yes


def valor_nulo(valor):
    return valor is None or (isinstance(valor, QVariant) and valor.isNull())


def normalizar(valor):
    return valor.strip().lower() if isinstance(valor, str) else valor


def tipo_suportado(campo):
    return campo.type() in TIPOS_INTEIROS or campo.type() in (TIPO_TEXTO, TIPO_DOUBLE)


def campos_unicos(camada):
    provedor = camada.dataProvider()
    campos = provedor.fields()
    vistos = {i: set() for i in range(campos.count()) if tipo_suportado(campos.at(i))}
    requisicao = QgsFeatureRequest()
    requisicao.setFlags(QgsFeatureRequest.Flag.NoGeometry)
    requisicao.setSubsetOfAttributes(list(vistos))

    for feicao in provedor.getFeatures(requisicao):
        for indice in list(vistos):
            valor = feicao[indice]
            if valor_nulo(valor) or (isinstance(valor, float) and not math.isfinite(valor)):
                del vistos[indice]
                continue
            valor = normalizar(valor)
            if valor in vistos[indice]:
                del vistos[indice]
            else:
                vistos[indice].add(valor)
        if not vistos:
            break
    return list(vistos)


def identificar_campo_filtro(camada):
    campos = camada.dataProvider().fields()
    unicos = campos_unicos(camada)
    chaves = camada.dataProvider().pkAttributeIndexes()
    if len(chaves) == 1 and chaves[0] in unicos:
        return chaves[0]
    for nomes, tipos in PRIORIDADES:
        for indice in unicos:
            campo = campos.at(indice)
            nome = campo.name().lower()
            if campo.type() in tipos and (not nomes or any(n in nome for n in nomes)):
                return indice
    return None


def aceita_campo_auxiliar(camada):
    provedor = camada.dataProvider()
    fonte = camada.source().split('|')[0].lower()
    if provedor.name().lower() in PROVEDORES_BANCO + PROVEDORES_WFS + ('delimitedtext',) or fonte.endswith('.csv'):
        return False
    capacidades = provedor.capabilities()
    return bool(
        not camada.readOnly()
        and capacidades & QgsVectorDataProvider.Capability.AddAttributes
        and capacidades & QgsVectorDataProvider.Capability.ChangeAttributeValues
    )


def criar_campo_auxiliar(camada):
    provedor = camada.dataProvider()
    if provedor.fields().lookupField(CAMPO_AUXILIAR) == -1:
        if not provedor.addAttributes([QgsField(CAMPO_AUXILIAR, TIPO_INT)]):
            raise ErroFiltro(traduzir("Failed to create auxiliary field"))
        camada.updateFields()
    indice = provedor.fields().lookupField(CAMPO_AUXILIAR)
    requisicao = QgsFeatureRequest()
    requisicao.setFlags(QgsFeatureRequest.Flag.NoGeometry)
    requisicao.setSubsetOfAttributes([])
    valores = {f.id(): {indice: n} for n, f in enumerate(provedor.getFeatures(requisicao), 1)}
    if indice == -1 or not provedor.changeAttributeValues(valores):
        raise ErroFiltro(traduzir("Failed to create auxiliary field"))
    return indice


def confirmar_campo_auxiliar(camada, iface):
    if camada.dataProvider().fields().lookupField(CAMPO_AUXILIAR) == -1:
        texto = traduzir(
            "The layer \"{layer}\" has no field with unique values to filter by.\n\n"
            "Do you want to create the field \"{field}\" with sequential numbers? "
            "This permanently changes the layer data.")
    else:
        texto = traduzir(
            "The layer \"{layer}\" has no field with unique values to filter by.\n\n"
            "Do you want to renumber the existing field \"{field}\"? This replaces its current values.")
    texto = texto.replace('{layer}', camada.name()).replace('{field}', CAMPO_AUXILIAR)
    return confirmar(iface, traduzir("Create auxiliary field?"), texto)


def formatar_valor(valor, provedor):
    if isinstance(valor, str):
        if provedor in ('delimitedtext', 'memory'):
            return QgsExpression.quotedString(valor)
        return "'" + valor.replace("'", "''") + "'"
    return repr(valor)


def montar_filtro(base, condicao):
    operador = 'NOT IN' if condicao.invertida else 'IN'
    filtro = f'"{condicao.campo}" {operador} ({condicao.valores})'
    if base and not base.lstrip().lower().startswith(('select', '<')):
        return f'({base}) AND {filtro}'
    return filtro


def registrar(camada, passo):
    HISTORICO[camada.id()].append(passo)
    DESFEITOS[camada.id()] = []


def passos_da_camada(camada):
    passos = HISTORICO.setdefault(camada.id(), [])
    filtro = camada.subsetString()
    if not passos or passos[-1].filtro != filtro:
        registrar(camada, Passo(filtro, filtro, None))
    return passos


def aplicar(camada, filtro):
    if not camada.setSubsetString(filtro):
        raise ErroFiltro(traduzir("The filter was not accepted by the layer"))


def aplicar_condicao(camada, passos, condicao):
    base = passos[-1].base
    aplicar(camada, montar_filtro(base, condicao))
    registrar(camada, Passo(camada.subsetString(), base, condicao))


def filtrar(camada, iface):
    provedor = camada.dataProvider()
    ids = camada.selectedFeatureIds()
    atributos = [f.attributes() for f in camada.getSelectedFeatures()]
    passos = passos_da_camada(camada)

    def restaurar():
        camada.setSubsetString(passos[-1].filtro)
        camada.selectByIds(ids)

    try:
        if passos[-1].filtro:
            aplicar(camada, '')

        indice = identificar_campo_filtro(camada)
        if indice is not None:
            valores = [a[indice] for a in atributos]
        else:
            if not aceita_campo_auxiliar(camada):
                raise ErroFiltro(traduzir("No field with unique values found"))
            if not confirmar_campo_auxiliar(camada, iface):
                restaurar()
                exibir_mensagem(iface, traduzir("Filter cancelled by user"), Qgis.MessageLevel.Info)
                return
            indice = criar_campo_auxiliar(camada)
            requisicao = QgsFeatureRequest().setFilterFids(ids)
            valores = [f[indice] for f in provedor.getFeatures(requisicao)]

        nome = provedor.fields().at(indice).name()
        lista = ','.join(formatar_valor(v, provedor.name().lower()) for v in valores)
        aplicar_condicao(camada, passos, Condicao(nome.replace('"', '""'), lista, False))
    except Exception:
        restaurar()
        raise

    exibir_mensagem(
        iface,
        f'{traduzir("Layer: ")}{camada.name()} - \n'
        f'{traduzir("Filtered features: ")}{len(valores)} - \n'
        f'{traduzir("Field used: ")}{nome}',
        Qgis.MessageLevel.Success
    )


def informar_resultado(camada, iface, texto):
    exibir_mensagem(
        iface, f'{traduzir(texto)} - {traduzir("Visible features: ")}{camada.featureCount()}',
        Qgis.MessageLevel.Success)


def voltar(camada, iface):
    passos = passos_da_camada(camada)
    if len(passos) < 2:
        exibir_mensagem(iface, traduzir("There is no previous filter"), Qgis.MessageLevel.Info)
        return
    aplicar(camada, passos[-2].filtro)
    DESFEITOS[camada.id()].append(passos.pop())
    informar_resultado(camada, iface, "Filter restored")


def retomar(camada, iface):
    passos = passos_da_camada(camada)
    desfeitos = DESFEITOS[camada.id()]
    if not desfeitos:
        exibir_mensagem(iface, traduzir("There is no filter to redo"), Qgis.MessageLevel.Info)
        return
    aplicar(camada, desfeitos[-1].filtro)
    passos.append(desfeitos.pop())
    informar_resultado(camada, iface, "Filter redone")


def inverter(camada, iface):
    passos = passos_da_camada(camada)
    condicao = passos[-1].condicao
    if condicao is None:
        exibir_mensagem(iface, traduzir("Filter the selected features before inverting"), Qgis.MessageLevel.Info)
        return
    aplicar_condicao(camada, passos, condicao._replace(invertida=not condicao.invertida))
    informar_resultado(camada, iface, "Filter inverted")


def remover(camada, iface):
    passos = passos_da_camada(camada)
    if not passos[-1].filtro:
        exibir_mensagem(iface, traduzir("The layer has no filter"), Qgis.MessageLevel.Info)
        return
    aplicar(camada, '')
    registrar(camada, Passo('', '', None))
    informar_resultado(camada, iface, "Filter removed")


def confirmar_wfs(camada, iface):
    total = camada.selectedFeatureCount()
    if camada.dataProvider().name().lower() not in PROVEDORES_WFS or total <= LIMITE_WFS:
        return True
    texto = traduzir(
        "{n} selected features can result in excessively long URLs, affecting the visualization of the layer "
        "in QGIS.\n\nIt is recommended to save the layer locally to apply filters to a large number of "
        "features.\n\nDo you want to proceed anyway?").replace('{n}', str(total))
    if confirmar(iface, traduzir("Large number of selected features in WFS layer"), texto):
        return True
    exibir_mensagem(iface, traduzir("Filter cancelled by user"), Qgis.MessageLevel.Info)
    return False


def executar(iface, operacao):
    camada = iface.activeLayer()
    erro = None
    if not isinstance(camada, QgsVectorLayer) or not camada.isValid():
        erro = "Select a valid vector layer"
    elif operacao is filtrar and not camada.selectedFeatureCount():
        erro = "No features selected"
    elif camada.isEditable():
        erro = "Save or cancel the layer edits before filtering"
    elif not camada.dataProvider().supportsSubsetString():
        erro = "This layer does not support filters"
    if erro:
        exibir_mensagem(iface, traduzir(erro), Qgis.MessageLevel.Warning)
        return

    try:
        if operacao is not filtrar or confirmar_wfs(camada, iface):
            operacao(camada, iface)
    except ErroFiltro as e:
        exibir_mensagem(iface, str(e), Qgis.MessageLevel.Critical)
    except Exception as e:
        exibir_mensagem(iface, traduzir("Error during filtering: ") + str(e), Qgis.MessageLevel.Critical)
        QgsMessageLog.logMessage(str(e), "FiltraSelecionados", Qgis.MessageLevel.Critical)


def esquecer_camadas(ids):
    for id_camada in ids:
        HISTORICO.pop(id_camada, None)
        DESFEITOS.pop(id_camada, None)


class FiltraSelecionadosPlugin:

    def __init__(self, iface):
        self.iface = iface
        self.acoes = []
        self.botao = None
        self.acao_barra = None

    def criar_acao(self, icone, texto, operacao):
        acao = QAction(icone, traduzir(texto), self.iface.mainWindow())
        acao.triggered.connect(lambda: executar(self.iface, operacao))
        self.iface.addPluginToMenu(traduzir("Filter Selected"), acao)
        self.acoes.append(acao)
        return acao

    def initGui(self):
        icone = QIcon(os.path.join(os.path.dirname(__file__), "icon.png"))
        principal = self.criar_acao(icone, "Filter Selected", filtrar)
        menu = QMenu(self.iface.mainWindow())
        for tema, texto, operacao in (
            ('/mActionUndo.svg', "Back to previous filter", voltar),
            ('/mActionRedo.svg', "Redo filter", retomar),
            ('/mActionInvertSelection.svg', "Invert filter", inverter),
            ('/mActionRemove.svg', "Remove filter", remover),
        ):
            menu.addAction(self.criar_acao(QgsApplication.getThemeIcon(tema), texto, operacao))

        menu.aboutToShow.connect(self.atualizar_menu)
        menu.aboutToHide.connect(self.liberar_acoes)

        self.botao = QToolButton()
        self.botao.setDefaultAction(principal)
        self.botao.setMenu(menu)
        self.botao.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        self.acao_barra = self.iface.addToolBarWidget(self.botao)
        QgsProject.instance().layersRemoved.connect(esquecer_camadas)

    def atualizar_menu(self):
        camada = self.iface.activeLayer()
        disponiveis = (False, False, False, False)
        if isinstance(camada, QgsVectorLayer) and camada.isValid() and not camada.isEditable():
            passos = passos_da_camada(camada)
            disponiveis = (
                len(passos) > 1, bool(DESFEITOS[camada.id()]),
                passos[-1].condicao is not None, bool(passos[-1].filtro))
        for acao, disponivel in zip(self.acoes[1:], disponiveis):
            acao.setEnabled(disponivel)

    def liberar_acoes(self):
        for acao in self.acoes:
            acao.setEnabled(True)

    def unload(self):
        QgsProject.instance().layersRemoved.disconnect(esquecer_camadas)
        for acao in self.acoes:
            self.iface.removePluginMenu(traduzir("Filter Selected"), acao)
        self.iface.removeToolBarIcon(self.acao_barra)
        self.botao.menu().deleteLater()
        self.botao.deleteLater()
        self.acoes.clear()
        HISTORICO.clear()
        DESFEITOS.clear()
