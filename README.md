# 📊 Comparador de Relatórios CSV (V8 - Diagnóstico Explicativo)

Um aplicativo de desktop simples e inteligente construído com **Python** e **Tkinter** para comparar o conteúdo de dois arquivos CSV (relatórios) e fornecer um diagnóstico detalhado sobre as divergências. É ideal para validar migrações de dados, mudanças de sistemas de relatórios ou garantir a consistência de dados.

---

## ✨ Recursos Principais

* **Detecção Inteligente:** Identifica automaticamente o delimitador e a linha de cabeçalho (ignorando metadados de rodapé/cabeçalho de relatório).
* **Normalização de Colunas:** Padroniza nomes de colunas comuns (`REV`, `AMOUNT`, `DATE`, etc.) para permitir a comparação entre relatórios com terminologias ligeiramente diferentes.
* **Limpeza Inteligente de Dados:** Tenta converter colunas relevantes para os tipos numérico (`float`) ou data, facilitando a comparação numérica.
* **Agrupamento de Duplicatas:** Se a chave de junção possuir duplicatas, o script agrupa automaticamente somando os valores numéricos para garantir uma comparação justa.
* **Diagnóstico Explicativo:** Para cada divergência de valor, o aplicativo fornece uma explicação sugerida (ex: "Diferença de Arredondamento", "Erro de Lógica/Filtro") com base na magnitude do desvio.
* **Interface Gráfica (GUI):** Fácil de usar com Tkinter, permitindo a seleção de arquivos e exibição clara do relatório de diagnóstico.

---

### Pré-requisitos

Certifique-se de ter o **Python** instalado e as bibliotecas necessárias. Você pode instalá-las usando o `pip`:

```bash
pip install pandas numpy
```

---

### Como Instalar

* Execute o arquivo gerar.executavel.bat.
* O arquivo executável estará disponível na pasta dist.