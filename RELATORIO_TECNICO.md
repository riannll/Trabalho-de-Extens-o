# RELATÓRIO TÉCNICO FINAL

**Disciplina:** Algoritmos e Estruturas de Dados  
**Aluno:** Rian Magalhães  
**Data:** 10 de Junho de 2026  

---

## 1. Introdução

O presente projeto consiste no desenvolvimento de um **Mapa de Métricas** — um sistema em Python para análise de desempenho empresarial. O objetivo é transformar dados brutos de vendas em informações estratégicas úteis para a tomada de decisão.

O sistema atende todos os requisitos propostos na atividade avaliativa final, demonstrando o domínio de algoritmos, estruturas de dados, análise de complexidade e visualização de dados.

## 2. Arquitetura do Sistema

O sistema foi desenvolvido de forma **modular**, seguindo boas práticas de programação:

- `main.py` → Interface do usuário (menu interativo)
- `data_loader.py` → Leitura e pré-processamento dos dados
- `metrics.py` → Cálculo dos KPIs
- `algorithms.py` → Busca Linear e Bubble Sort
- `structures.py` → Pilha (Stack) para histórico
- `visualization.py` → Geração de gráficos
- `complexity_analysis.py` → Análise de Complexidade

## 3. Modelagem dos Dados

**Estrutura do arquivo `vendas.csv`**:
- `data`: Data da venda
- `produto`: Nome do produto
- `quantidade`: Quantidade vendida
- `preco_unitario`: Preço de venda
- `custo_unitario`: Custo do produto
- `regiao`: Região geográfica

Os dados são carregados como **lista de dicionários**, estrutura adequada para o processamento exigido.

## 4. Funcionalidades Implementadas

### 4.1 Coleta e Estruturação de Dados
- Leitura de arquivo CSV
- Criação automática de arquivo de exemplo
- Conversão de tipos e limpeza básica

### 4.2 Processamento e Análise Algorítmica
- **KPIs calculados**: Faturamento Total, Lucro Total, Ticket Médio e Margem de Lucro
- **Busca Linear**: O(n) – busca por produto
- **Bubble Sort**: Implementado manualmente para ordenação por quantidade vendida

### 4.3 Estruturas de Dados Avançadas
- **Pilha (Stack)**: Utilizada para armazenar o histórico de relatórios gerados.

### 4.4 Análise Temporal
- Comparação de faturamento entre períodos
- Cálculo de variação percentual

### 4.5 Visualização
- Gráfico de barras: Vendas por Região
- Gráfico de barras: Top 5 Produtos Mais Vendidos
- Gráficos salvos automaticamente em `outputs/`

### 4.6 Funcionalidade Avançada
- **Detecção de Anomalias**: Identifica vendas com valores fora de 2 desvios padrão da média.

## 5. Análise de Complexidade (Big O)

| Algoritmo              | Complexidade | Justificativa |
|------------------------|--------------|-------------|
| Busca Linear           | O(n)         | Percorre todos os elementos no pior caso |
| Bubble Sort            | O(n²)        | Dois loops aninhados |
| Cálculo de KPIs        | O(n)         | Uma única passagem |
| Detecção de Anomalias  | O(n)         | Duas passadas lineares |

## 6. Justificativa da Estrutura de Dados

A **Pilha (Stack)** foi escolhida por ser a estrutura mais adequada para manter o **histórico de relatórios**. Seu comportamento LIFO (Last In, First Out) permite que o usuário visualize as análises mais recentes primeiro.

## 7. Contribuição para Tomada de Decisão

O sistema auxilia a empresa nas seguintes decisões estratégicas:
- Identificar regiões com melhor desempenho
- Detectar produtos mais rentáveis
- Identificar anomalias (possíveis fraudes ou picos de venda)
- Acompanhar evolução temporal das vendas
- Avaliar margem de lucro por período

## 8. Conclusão

O projeto permitiu consolidar conceitos fundamentais de algoritmos, estruturas de dados, análise de complexidade e visualização de dados. O sistema desenvolvido é funcional, modular e atende plenamente aos requisitos da atividade.

---

**Referências Bibliográficas**
- Cormen, T. H. et al. *Introduction to Algorithms*.
- Documentação oficial Python 3.
- Documentação Matplotlib.

---

**Fim do Relatório**