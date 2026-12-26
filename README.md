# Filter Selected (Filtra Selecionados)

**English** | [Português](#português)

QGIS plugin that filters the active vector layer by the selected features, choosing the most suitable field automatically. Works with QGIS 3 (Qt5) and QGIS 4 (Qt6), in English and Portuguese.

## How it works

The plugin looks for a field with unique values and no nulls, in this order:

1. primary key;
2. integer fields with `fid`, `id` or `cod` in the name;
3. text fields with `id`, `cod` or `nome` in the name;
4. other integer, text and decimal fields.

If no field is suitable:

- **Editable files and temporary layers:** the plugin asks whether it may create the field `id_row_nr` with sequential numbers. Nothing is changed without your confirmation.
- **Databases, CSV, WFS and non-editable layers:** the plugin shows a message and keeps the existing filter.

## Usage

1. Select features in the active layer.
2. Click the **Filter Selected** button on the toolbar or open **Plugins → Filter Selected**.
3. A message shows how many features were filtered and which field was used.

The arrow next to the button opens the other options:

- **Back to previous filter:** undoes one step at a time, back to the filter the layer had at the start.
- **Redo filter:** reapplies what was undone, like "Redo" in a text editor. A new filter discards those steps.
- **Invert filter:** swaps visible and hidden features. A second click undoes it.
- **Remove filter:** shows all features.

To refine, select among the features already filtered and click the button again. The history is kept for each layer while QGIS is open.

QGIS does not accept filters on layers in edit mode: save or cancel the edits first.

## Installation

In QGIS, open **Plugins → Manage and Install Plugins**, search for "Filter Selected" and click **Install Plugin**.

## Requirements

QGIS 3.16 or later. No additional Python packages.

## Changelog

### 3.1
- New: go back to the previous filter and redo what was undone, step by step, with history for each layer
- New: invert filter, which swaps visible and hidden features
- New: remove filter
- Security: SQL queries built from text were removed; the primary key now comes from the QGIS API
- Changed: asks for confirmation before creating or renumbering the field `id_row_nr`
- Fixed: success message shown when the filter had not been applied (values with apostrophes, date fields, layers in edit mode)
- Fixed: unique 64-bit integer fields were ignored, and `id_row_nr` was created without need
- Fixed: null values were not detected
- Fixed: GeoJSON, FlatGeobuf and other editable formats were refused
- Fixed: the previous filter and the selection were lost when no field was suitable
- Changed: much faster on large layers
- Changed: minimum version is now QGIS 3.16

### 3.0
- Compatibility with Qt6

## Contributing

Bug reports and suggestions: https://github.com/TiagoJoseMS/Filtra_Selecionados/issues

## License

GNU General Public License v2.0. See [LICENSE](LICENSE).

## Author

Tiago José M Silva · [@TiagoJoseMS](https://github.com/TiagoJoseMS)

---

## Português

[English](#filter-selected-filtra-selecionados) | **Português**

Plugin do QGIS que filtra a camada vetorial ativa pelas feições selecionadas, escolhendo sozinho o campo mais adequado. Funciona no QGIS 3 (Qt5) e no QGIS 4 (Qt6), em português e inglês.

### Como funciona

O plugin procura um campo com valores únicos e sem nulos, nesta ordem:

1. chave primária;
2. campos inteiros com `fid`, `id` ou `cod` no nome;
3. campos de texto com `id`, `cod` ou `nome` no nome;
4. outros campos inteiros, de texto e decimais.

Se nenhum campo servir:

- **Arquivos editáveis e camadas temporárias:** o plugin pergunta se pode criar o campo `id_row_nr` com números sequenciais. Nada é alterado sem a sua confirmação.
- **Bancos de dados, CSV, WFS e camadas não editáveis:** o plugin avisa e mantém o filtro que já existia.

### Como usar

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

### Instalação

No QGIS, abra **Complementos → Gerenciar e Instalar Complementos**, procure por "Filtra Selecionados" e clique em **Instalar**.

### Requisitos

QGIS 3.16 ou superior. Não exige pacotes Python adicionais.

### Histórico de versões

#### 3.1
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

#### 3.0
- Compatibilidade com Qt6

### Contribuição

Erros e sugestões: https://github.com/TiagoJoseMS/Filtra_Selecionados/issues

### Licença

GNU General Public License v2.0. Veja o arquivo [LICENSE](LICENSE).

### Autor

Tiago José M Silva · [@TiagoJoseMS](https://github.com/TiagoJoseMS)
