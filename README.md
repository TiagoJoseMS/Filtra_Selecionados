# Filtra Selecionados (Filter Selected)

Plugin do QGIS que filtra a camada vetorial ativa pelas feições selecionadas, escolhendo sozinho o campo mais adequado. Funciona no QGIS 3 (Qt5) e no QGIS 4 (Qt6), em português e inglês.

*QGIS plugin that filters the active vector layer by the selected features, choosing the most suitable field automatically. Interface in English and Portuguese.*

## Como funciona

O plugin procura um campo com valores únicos e sem nulos, nesta ordem:

1. chave primária;
2. campos inteiros com `fid`, `id` ou `cod` no nome;
3. campos de texto com `id`, `cod` ou `nome` no nome;
4. outros campos inteiros, de texto e decimais.

Se nenhum campo servir:

- **Arquivos editáveis e camadas temporárias:** o plugin pergunta se pode criar o campo `id_row_nr` com números sequenciais. Nada é alterado sem a sua confirmação.
- **Bancos de dados, CSV, WFS e camadas não editáveis:** o plugin avisa e mantém o filtro que já existia.

## Como usar

1. Selecione as feições na camada ativa.
2. Clique no botão **Filtra Selecionados** na barra de ferramentas ou use o menu **Complementos → Filtra Selecionados**.
3. Uma mensagem mostra quantas feições foram filtradas e o campo utilizado.

A seta ao lado do botão abre as outras opções:

- **Voltar ao filtro anterior:** desfaz uma etapa por vez, até o filtro que a camada tinha no início.
- **Retomar filtro:** reaplica o que foi desfeito, como o "Refazer" de um editor de texto. Um filtro novo descarta essas etapas.
- **Inverter filtro:** troca as feições visíveis pelas ocultas. Um segundo clique desfaz.
- **Remover filtro:** mostra todas as feições.

Para refinar, selecione entre as feições já filtradas e clique de novo no botão. O histórico é guardado por camada enquanto o QGIS estiver aberto.

Camadas em edição não aceitam filtro no QGIS: salve ou cancele a edição antes.

## Instalação

No QGIS, abra **Complementos → Gerenciar e Instalar Complementos**, procure por "Filtra Selecionados" e clique em **Instalar**.

## Requisitos

QGIS 3.16 ou superior. Não exige pacotes Python adicionais.

## Histórico de versões

### 3.1
- Novo: voltar ao filtro anterior e retomar o que foi desfeito, etapa por etapa, com histórico por camada
- Novo: inverter filtro, que troca as feições visíveis pelas ocultas
- Novo: remover filtro
- Segurança: consultas SQL montadas a partir de texto foram removidas; a chave primária agora vem da API do QGIS
- Alterado: pede confirmação antes de criar ou renumerar o campo `id_row_nr`
- Corrigido: mensagem de sucesso quando o filtro não tinha sido aplicado (valores com apóstrofo, campos de data, camadas em edição)
- Corrigido: campos únicos de inteiro de 64 bits eram ignorados, e o `id_row_nr` era criado sem necessidade
- Corrigido: valores nulos não eram detectados
- Corrigido: GeoJSON, FlatGeobuf e outros formatos editáveis eram recusados
- Corrigido: o filtro anterior e a seleção eram perdidos quando nenhum campo servia
- Alterado: muito mais rápido em camadas grandes
- Alterado: a versão mínima passa a ser o QGIS 3.16

### 3.0
- Compatibilidade com Qt6

## Contribuição

Erros e sugestões: https://github.com/TiagoJoseMS/Filtra_Selecionados/issues

## Licença

GNU General Public License v2.0. Veja o arquivo [LICENSE](LICENSE).

## Autor

Tiago José M Silva · [@TiagoJoseMS](https://github.com/TiagoJoseMS)
