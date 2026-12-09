# Estudo Piloto Integrado no Ipea: apêndices e anexos

Material complementar do relatório **"Estudo Piloto Integrado no Ipea: Gestão do Conhecimento, Gestão de Processos e Transformação Digital"**, que relata o estudo piloto conduzido entre julho e outubro de 2026 nos processos de **Gestão de Termos de Execução Descentralizada (TEDs)** e de **Avaliação de Estágio Probatório** do Instituto de Pesquisa Econômica Aplicada (Ipea).

O piloto integrou dois projetos de pesquisa do Ipea:

- *Gestão do Conhecimento nos Processos de Gestão Pública* (GC/GP), Meta 3 - Mapeamento e Diagnóstico;
- *Transformação Digital na Administração Pública Federal: Automação de tarefas e business intelligence* (TD), Meta 5 - Implantação Piloto.

**Equipes.** GC/GP: Wagner Cardoso dos Santos (coordenador), Jane Lucia Silva Santos, Luiz Eduardo Giovanelli, Darci de Borba Santos Júnior e Jhonathan Divino Ferreira dos Santos. TD: Darci de Borba Santos Júnior, Leonardo Enrico Marchioro Mendes, Diego André Sant'Ana e Wesley Marcos de Almeida.

O relatório traz os resultados e as figuras explicativas, como os fluxogramas e os Canvas. Este repositório reúne a documentação completa dos processos, as especificações técnicas das soluções digitais, o código, os instrumentos de coleta, os resultados anonimizados e os normativos de referência.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25014812.svg)](https://doi.org/10.5281/zenodo.25014812)

**DOI:** [10.5281/zenodo.25014812](https://doi.org/10.5281/zenodo.25014812)

## Conteúdo

| Pasta | Conteúdo | Seções do relatório |
|---|---|---|
| `A_Documentacao_TED/` | Documentação do processo de Gestão de TEDs (Ipea como unidade descentralizada): Canvas, fluxogramas BPMN (Bizagi `.bpm`, PDF e PNG) e Guia de Processos BC-SEI, nas versões inicial e final (v5.0, 02/10/2026); Guia publicado no SEI; nota de alinhamentos entre áreas | 5.2 |
| `B_Documentacao_Estagio_Probatorio/` | Documentação da Avaliação de Estágio Probatório (Fluxos A e B): Canvas, fluxogramas BPMN e Guia de Processos BC-SEI, nas versões inicial e final (v2/v2.1) | 6.2 |
| `C_Entregas_digitais_Estagio_Probatorio/` | Especificação dos alertas automáticos (Power Automate/Microsoft Lists) e do painel de Estágio Probatório (GovHub/Superset) | 6.3 |
| `D_Entregas_digitais_Controle_TED/` | Especificação dos alertas automáticos de vigência e fiscalização e do painel "TED - Planos, Metas e Produtos" | 5.3 |
| `E_Integracao_TransfereGov_Superset/` | Arquitetura, entidades, visões SQL e regras de qualidade da integração; código de extração da API pública do TransfereGov (`codigo/`); dados públicos de exemplo extraídos em 11/09/2026 (`dados_exemplo/`); relato dos testes de integração entre Power Automate e Superset | 5.3 |
| `F_Instrumentos_de_coleta/` | Questionário de diagnóstico preliminar "Processos Gerenciais e Maturidade Digital no Ipea" e questionário de avaliação do piloto (v3) | 4.3 |
| `G_Resultados_questionario_avaliacao/` | Respostas anonimizadas às questões fechadas (7 respondentes) e tabelas de frequência por processo (CSV e PDF) | 5.5, 6.5 e 7 |
| `H_Diagnostico_e_avaliacao_detalhados/` | Diagnóstico preliminar por dimensão e avaliação detalhada de cada processo | 5.1, 5.5, 6.1 e 6.5 |
| `I_Plano_do_Piloto/` | Plano do Piloto Integrado (papéis, *sprints* e entregáveis) e proposta de agenda | 2 e 4 |
| `J_Modelos_e_ferramentas/` | Modelos reutilizáveis: Canvas do Processo, Guia BC-SEI (inclusive código-fonte HTML para o SEI), ficha cadastral para BPMN e roteiro de avaliação de processos | 9.5 |
| `Anexo_Normativos/` | Atos normativos públicos usados no mapeamento (estágio probatório e TED) | 3 e Referências |
| `docs/` | Inventário do material e critérios de inclusão e exclusão | - |

## Formato dos arquivos

Os documentos estão em PDF, para leitura direta no navegador, e as tabelas, em CSV. Foram mantidos os formatos nativos dos fluxogramas do Bizagi (`.bpm`), do código e das páginas HTML dos Guias para o SEI.

## Proteção de dados

Este repositório não contém gravações, transcrições, listas de presença, respostas individuais identificáveis nem credenciais. As respostas ao questionário foram anonimizadas: identificadores, setor, papel e respostas abertas foram removidos e a ordem das linhas foi embaralhada. Nos Guias de Processos, nomes e e-mails pessoais foram substituídos pela unidade responsável. Os critérios estão em `docs/INVENTARIO.md`.

## Reprodução da extração de dados

```bash
pip install requests
python E_Integracao_TransfereGov_Superset/codigo/extrair_transferegov.py
```

O script consulta a API pública `https://api.transferegov.gestao.gov.br/ted`, filtra os instrumentos em que o Ipea atua como unidade descentralizadora ou executora e grava 13 arquivos CSV (UTF-8-SIG) na pasta `transferegov_csv/`. A carga no banco analítico e as visões do Superset estão descritas no documento da pasta `E_`.

## Como citar

SANTOS JÚNIOR, Darci de Borba *et al*. *Estudo Piloto Integrado no Ipea*: apêndices e anexos (Gestão do Conhecimento, Gestão de Processos e Transformação Digital). Versão 1.0.1. Zenodo, 2026. DOI: https://doi.org/10.5281/zenodo.25014812.

Ver também `CITATION.cff`.

## Licenças

- Documentos, figuras e dados produzidos pelas equipes: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Código (`E_Integracao_TransfereGov_Superset/codigo/`): licença MIT (`LICENSE-CODE`).
- `Anexo_Normativos/`: atos oficiais reproduzidos para referência. Não são protegidos por direito autoral (Lei nº 9.610/1998, art. 8º, IV), e o Manual de Parcerias do Ipea mantém as condições de uso de sua publicação original.
