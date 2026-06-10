# 🛒 Motor de Mineração de Regras de Associação (Market Basket Analysis)

Um sistema completo de inteligência comercial focado em analisar o comportamento de carrinhos de compras (*Cesta de Produtos*), utilizando o algoritmo Apriori para minerar afinidades ocultas e automatizar estratégias de cross-selling e posicionamento físico de inventários.

---

## 🎯 O Problema de Negócio (As-Is vs. To-Be)

* **Cenário Antigo (As-Is):** Gerentes de Trade Marketing, analistas de e-commerce e diretores de redes de varejo organizam a disposição de gôndolas físicas ou criam banners de recomendação baseando-se apenas em relatórios simples de curvas ABC (itens mais vendidos individualmente). Esse isolamento analítico ignora quais produtos dependem da presença de outros no mesmo ato de compra, perdendo oportunidades de associar produtos de alta margem a itens de alta popularidade e gerando layouts de lojas geograficamente ineficientes que frustram a jornada do cliente.
* **Cenário Moderno (To-Be):** O ecossistema passa a atuar de forma preditiva e indutiva. Ao processar milhares de tickets históricos de vendas simultaneamente, o sistema revela regras de associação matemáticas claras. Descobre-se, por exemplo, que compradores de uma marca de café específica possuem um fator de impulso de compra (Lift) 4 vezes superior para um tipo de biscoito artesanal. O time operacional pode usar esses insights para planejar displays promocionais ao lado de caixas registradoras, otimizar clusters de gôndolas e personalizar campanhas direcionadas de e-mail marketing com alta conversão.

---

## 🧠 Engenharia Matemática & Fundamentos Estatísticos

O pipeline de dados opera sobre a mineração de dados esparsos através de três pilares de avaliação:

1. **Codificação Binária Transacional (One-Hot Encoding):** Ingestão de compras textuais heterogêneas e conversão para matrizes binárias booleanas indexadas por produtos via `TransactionEncoder`. Esse tratamento de álgebra linear é mandatório para alimentar o motor do Apriori sem exaustão de memória computacional.
2. **Filtragem de Itemsets via Algoritmo Apriori:** Redução do espaço de busca utilizando a propriedade de fechamento descendente do Apriori (um itemset só pode ser frequente se todos os seus subconjuntos também o forem). O sistema avalia a popularidade global através da métrica de Suporte:
   $$\text{Suporte}(A \rightarrow B) = P(A \cap B) = \frac{\text{Transações contendo } A \text{ e } B}{\text{Total de Transações}}$$
3. **Mapeamento de Força e Relevância Comercial:** Geração e computação de regras fundamentadas em duas métricas críticas:
   * **Confiança (Assertividade):** Mede a taxa de acerto condicional da recomendação:
     $$\text{Confiança}(A \rightarrow B) = P(B|A) = \frac{\text{Suporte}(A \cap B)}{\text{Suporte}(A)}$$
   * **Lift (Fator de Impulso / Alavancagem):** Avalia o quanto a venda do item $A$ de fato impulsiona a venda do item $B$, blindando a análise contra produtos que aparecem juntos meramente por acaso (itens muito populares como água ou pão):
     $$\text{Lift}(A \rightarrow B) = \frac{\text{Suporte}(A \cap B)}{\text{Suporte}(A) \times \text{Suporte}(B)}$$
     *Um Lift > 1 indica uma real dependência positiva e uma oportunidade valiosa de recomendação.*

---

## 🚀 Funcionalidades Chave

* **Desacoplamento e Tratamento de Tipos Complexos:** Limpeza interna que intercepta os objetos nativos `frozenset` da biblioteca de mineração, convertendo-os em strings legíveis unidas por delimitadores comuns para apresentação corporativa.
* **Mecanismo de Busca Cruzada Textual:** Campo de entrada reativo para filtrar e focar em produtos específicos, localizando se o item atua como indutor (Antecedente) ou receptor (Consequente) do gatilho de compra.
* **Cards Dinâmicos de Desempenho Operacional:** Exibição macro das médias de assertividade e alavancagem para auferir a qualidade do lote de regras filtradas em tempo real.
* **Exportação Industrial Desacoplada:** Componente de extração que converte a tabela tratada e estilizada em um arquivo CSV puro voltado para consumo imediato em ferramentas de BI (Power BI, Tableau) ou acionamento pelo time de growth.

---

## 🛠️ Como Executar o Projeto

Certifique-se de ter o gerenciador de pacotes moderno **`uv`** instalado em sua máquina.

1. Instale as dependências declaradas no ambiente virtual:
```bash
uv pip install -r requirements.txt