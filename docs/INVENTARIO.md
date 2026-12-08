# Inventário do material do Estudo Piloto Integrado

Inventário do pacote `Piloto` (437 arquivos, cerca de 220 MB) e decisão sobre cada grupo: entra no repositório público, fica sob guarda das equipes ou fica de fora. A cópia integral está na pasta do projeto no Dropbox (`Projeto GC e TD/Piloto`).

## 1. Incluído no repositório

| Grupo | Origem no pacote | Pasta no repositório | Observação |
|---|---|---|---|
| Documentação TED, versões inicial e final | `Apendices TED_documentação` | `A_` | Nomes de arquivo padronizados |
| Documentação Estágio Probatório, versões inicial e final | `Apendices EP_documentação`; versão inicial do Guia em `.docx` (`Processos estudados/1-Estágio probatório/old`) | `B_` | Nome e e-mail do servidor responsável substituídos pela unidade (CODEP). O PDF "ambiente SEI" da v1 foi substituído pela versão gerada a partir do arquivo editável, já anonimizada |
| Entregas digitais (Apêndices A e B do relatório TD) | `Apêndice A`, `Apêndice B` | `C_`, `D_` | Convertidos para PDF |
| Integração TransfereGov-Superset (Apêndice C do relatório TD) | `Apêndice C`; `Ferramentas e modelos/Superset` | `E_` | **Acrescentados:** código de extração (notebook v2, sem saídas, e `.py`), CSVs públicos de exemplo e relato dos testes de integração |
| Questionários | `Apêndice D`; `Apêndice_Questionário_Diagnostico` | `F_` | Instrumentos em branco |
| Resultados do questionário de avaliação | `Apêndice E` | `G_` | **Anonimizado:** sem ID, data, semente, setor, papel ou respostas abertas; linhas embaralhadas; acrescidas tabelas de frequência |
| Diagnóstico e avaliação detalhados | Relatório técnico GC/GP (seções 4 e 5) | `H_` | **Novo:** detalhamento por dimensão e por processo, que ficou fora do corpo do relatório unificado |
| Plano do Piloto e agenda | `Fase 3 - Plano do Piloto Integrado`; `Fase 3 - Proposta Agenda` | `I_` | **Acrescentado** |
| Modelos e ferramentas | `Ferramentas e modelos`; `Ficha_Cadastral_BPMN.docx` | `J_` | **Acrescentado**, para viabilizar a replicação |
| Normativos públicos | `ANEXOS_Normativos` | `Anexo_Normativos/` | Duplicata da Portaria TCU nº 121/2025 removida |

## 2. Mantido sob guarda das equipes (não publicar)

| Item | Motivo |
|---|---|
| Gravações, transcrições e resumos de reuniões (`Gravações e Transcrições`, `Reunião 13_10`, `REUNIÕES_CGPES e CGCAP`) | Falas identificadas e dados pessoais |
| Relatório de presença (`.csv`), `Lista Participantes Setores.txt`, `Pontos de Contato.xlsx`, `e-mail.docx` | Dados pessoais de contato |
| Respostas individuais ao questionário (`Apêndice E` original, `Resultado do questionário.xlsx`, `statistic-survey*.xlsx`, `ResultadoConsolidadoQuestionário-IPEA*.pdf`) e respostas ao diagnóstico | Possibilidade de reidentificação com 7 respondentes |
| Revisões comentadas pelas áreas (`Processos estudados/2-TED/Revisões`) | Documentos de trabalho com comentários nominais; a trilha de versões está resumida no histórico do Guia (relatório, Quadro 4) |
| Parecer nº 00018/2026/PFIPEA, minuta de Nota Técnica de governança (COPEQ), apresentação da área sobre TED, guia interno "Informações sobre o Estágio Probatório" | Documentos internos ou de circulação restrita; citados apenas como referência |
| Exportações de *datasets* do Superset (`All_Datasets_Superset`) e `Dataset_List.xlsx` | Revelam a estrutura do ambiente analítico institucional e incluem *datasets* de pessoal alheios ao piloto |
| Painéis HTML (`painel_subpainel_teds_ipea.html`, `novo_painel_teds_ipea.html`) | Podem conter dados de instrumentos e de responsáveis; avaliar antes de publicar |

## 3. Excluído

| Item | Motivo |
|---|---|
| `Ferramentas e modelos/Superset/ipea-507917-*.json` | **Chave privada de conta de serviço do Google.** Não deve ser publicada; recomenda-se revogá-la e removê-la da pasta sincronizada |
| Pastas `old/`, versões intermediárias e duplicatas | Substituídas pelas versões inicial e final |
| `Aula 4_*.pdf`, logotipos do Ipea | Material didático de terceiros e identidade visual institucional |
| Relatórios técnicos de origem (GC v1 e TD v2/v3) | Consolidados no relatório unificado |

## 4. Itens que ainda podem ser incorporados

- Visões SQL (`vw_plano_meta_produto`, `ted_vigencia_mensal`) em arquivos `.sql`, se as definições forem exportadas do banco analítico (hoje descritas apenas no documento da pasta `E_`).
- Exportação dos fluxos do Power Automate (pacote `.zip`), sem conexões nem credenciais.
- Exportação dos painéis do Superset (`dashboard_export.zip`), com dados de exemplo fictícios.
- Prints dos painéis com dados anonimizados (os documentos C e D citam os prints, mas não os trazem como imagem).
- Versão publicada do Guia de Estágio Probatório no SEI, depois de resolvidas as inconsistências sobre os ciclos do Fluxo A e a forma de publicação da homologação.

## 5. Formato dos arquivos

Para permitir a leitura direta no navegador, os documentos do repositório estão em PDF, e as tabelas, em CSV. Os arquivos editáveis originais (Word, PowerPoint e Excel) permanecem na pasta do projeto, sob guarda das equipes. Mantiveram-se os formatos nativos apenas onde são necessários à reutilização: fluxogramas do Bizagi (`.bpm`), código (`.py` e `.ipynb`), páginas HTML dos Guias para o SEI e dados em CSV.
