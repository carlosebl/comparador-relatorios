import pandas as pd
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import os
import csv
import numpy as np
import traceback
import io
import difflib
import re

class CSVComparatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Comparador de Relatórios (V8 - Diagnóstico Explicativo)")
        self.root.geometry("1150x850")
        
        self.file1_path = tk.StringVar()
        self.file2_path = tk.StringVar()
        
        self.create_widgets()

    def create_widgets(self):
        # --- Seleção ---
        select_frame = tk.LabelFrame(self.root, text="Seleção de Arquivos", padx=10, pady=10, font=("Arial", 10, "bold"))
        select_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(select_frame, text="Arquivo 1:").grid(row=0, column=0, sticky="w")
        tk.Entry(select_frame, textvariable=self.file1_path, width=70).grid(row=0, column=1, padx=5)
        tk.Button(select_frame, text="Selecionar...", command=lambda: self.select_file(1)).grid(row=0, column=2)
        
        tk.Label(select_frame, text="Arquivo 2:").grid(row=1, column=0, sticky="w")
        tk.Entry(select_frame, textvariable=self.file2_path, width=70).grid(row=1, column=1, padx=5)
        tk.Button(select_frame, text="Selecionar...", command=lambda: self.select_file(2)).grid(row=1, column=2)

        # --- Botão Ação ---
        tk.Button(self.root, text="🧠 ANALISAR DADOS", command=self.run_comparison, 
                  bg="#319633", fg="white", font=("Arial", 12, "bold"), height=2, cursor="hand2").pack(fill="x", padx=20, pady=10)

        # --- Resultados ---
        result_frame = tk.LabelFrame(self.root, text="Relatório de Diagnóstico", padx=10, pady=10, font=("Arial", 10, "bold"))
        result_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.result_text = scrolledtext.ScrolledText(result_frame, height=20, font=("Consolas", 10))
        self.result_text.pack(fill="both", expand=True)
        
        # Cores e Estilos
        self.result_text.tag_config("success", foreground="green")
        self.result_text.tag_config("error", foreground="red", font=("Consolas", 10, "bold"))
        self.result_text.tag_config("warning", foreground="#FF8C00", font=("Consolas", 10, "bold")) 
        self.result_text.tag_config("header", font=("Consolas", 11, "bold"), background="#E0E0E0")
        self.result_text.tag_config("info", foreground="blue")
        self.result_text.tag_config("explanation", foreground="purple", font=("Consolas", 10, "italic"))
        self.result_text.tag_config("critical", foreground="white", background="red", font=("Consolas", 11, "bold"))

    def select_file(self, file_num):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("All", "*.*")])
        if path:
            if file_num == 1: self.file1_path.set(path)
            else: self.file2_path.set(path)

    def get_delimiter(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                return csv.Sniffer().sniff(f.read(4096)).delimiter
        except: return ',' 

    def auto_detect_header_row(self, file_path, delimiter):
        garbage_words = ["data extract", "produced by", "filters applied", "filter:", "report generated"]
        best_idx = 0
        max_cols = 0
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                lines = [f.readline() for _ in range(30)]
            for i, line in enumerate(lines):
                if not line.strip(): continue 
                if any(w in line.lower() for w in garbage_words): continue
                try:
                    cols = len(list(csv.reader([line], delimiter=delimiter))[0])
                except: cols = 0
                if cols > max_cols:
                    max_cols = cols
                    best_idx = i
            return best_idx
        except: return 0 

    def load_csv_safe(self, file_path, skip_lines, delimiter):
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            for _ in range(skip_lines): next(f) 
            header = f.readline().strip()
            content = f.read()
        return pd.read_csv(io.StringIO(header + '\n' + content), sep=delimiter, on_bad_lines='skip', dtype=str)

    def log(self, msg, tag=None):
        self.result_text.insert(tk.END, msg + "\n", tag)
        self.result_text.see(tk.END)
        self.root.update_idletasks()

    def check_filename_similarity(self, f1, f2):
        name1 = os.path.basename(f1).lower()
        name2 = os.path.basename(f2).lower()
        clean1 = ''.join([c for c in name1 if c.isalpha()])
        clean2 = ''.join([c for c in name2 if c.isalpha()])
        return difflib.SequenceMatcher(None, clean1, clean2).ratio(), name1, name2

    def normalize_column_names(self, df):
        new_cols = []
        for col in df.columns:
            clean = re.sub(r'[#\(\)]', '', col)
            clean = re.sub(r'\b(DAILY|TOTAL)\b', '', clean, flags=re.IGNORECASE)
            clean = clean.strip().upper().replace('  ', ' ')
            
            synonyms = {
                'MONTH': 'DATE',
                'DATE': 'DATE',
                'MONTH_ORDER_DATE': 'DATE', 
                'REV': 'REVENUE',
                'REV.': 'REVENUE',
                'REVENUE': 'REVENUE',
                'DEPOT': 'LOCATION',
                'DEPOT NAME': 'LOCATION',
                'LOCATION': 'LOCATION',
                'LOCATION NAME': 'LOCATION',
                'DRIVER ID': 'DRIVER_ID',
                'DAY': 'DAY_NUM',
                'DAY_OF_MONTH': 'DAY_NUM', 
                'ORDER_DAY': 'DAY_NUM', 
                'BUDGET': 'BUDGET',
                'AMOUNT': 'REVENUE',
                'ORDER_AMOUNT_EXCL_VAT SUM': 'REVENUE', 
                'TOTAL € AMOUNT': 'REVENUE',
                'TOTAL € RECEIVABLE AMOUNT': 'REVENUE',
                'SERVICE': 'SERVICE_TYPE',
                'ORDER TYPE': 'SERVICE_TYPE'
            }
            
            mapped_name = synonyms.get(clean, clean)
            if mapped_name == clean: 
                if 'AMOUNT' in clean and 'VAT' in clean: mapped_name = 'REVENUE'
                elif 'RECEIVABLE' in clean: mapped_name = 'REVENUE'
            
            new_cols.append(mapped_name)
        
        df.columns = new_cols
        return df

    def smart_data_cleaning(self, df):
        for col in df.columns:
            if df[col].dtype == 'object':
                # Data
                if 'DATE' in col or 'MONTH' in col:
                    try:
                        temp_date = pd.to_datetime(df[col], errors='coerce')
                        if temp_date.notna().sum() > 0.5 * len(temp_date):
                            df[col] = temp_date.dt.strftime('%Y-%m')
                            continue 
                    except: pass

                # Inteiro (Day, ID)
                if 'DAY' in col or 'NUM' in col or 'ID' in col:
                     try:
                        temp_float = pd.to_numeric(df[col], errors='coerce').fillna(0)
                        df[col] = temp_float.astype(int)
                        continue
                     except: pass

                # Float
                try:
                    cleaned = df[col].astype(str).str.replace(r'[$,R\s]', '', regex=True)
                    temp = pd.to_numeric(cleaned, errors='coerce')
                    if temp.notna().sum() > 0.8 * len(temp):
                        df[col] = temp.fillna(0)
                    else:
                        df[col] = df[col].astype(str).str.strip().str.upper()
                except: pass
        return df

    def explain_divergence(self, diff_value, total_value, rows_with_error, col_name):
        """Gera uma explicação amigável para o usuário sobre o erro"""
        
        impact_percent = (diff_value / total_value * 100) if total_value != 0 else 100
        
        explanation = ""
        
        if rows_with_error > 0:
             explanation += f"   👉 DIAGNÓSTICO: {rows_with_error} linhas específicas não batem.\n"

        if abs(diff_value) < 5.0:
            explanation += "   💡 CAUSA PROVÁVEL: Diferença de arredondamento (Centavos).\n"
            explanation += "      Geralmente aceitável em grandes volumes."
        elif impact_percent < 2.0:
             explanation += f"   💡 CAUSA PROVÁVEL: Limpeza de Dados (Impacto Baixo: {impact_percent:.2f}%).\n"
             explanation += "      O novo relatório pode estar filtrando registros 'sujos' (ex: sem data) que existiam no antigo."
        else:
             explanation += f"   ⚠️ CAUSA PROVÁVEL: Erro de Lógica ou Filtro (Impacto Alto: {impact_percent:.2f}%).\n"
             explanation += "      Verifique se algum filtro importante (ex: Status, Cliente) foi esquecido."

        return explanation

    def run_comparison(self):
        f1, f2 = self.file1_path.get(), self.file2_path.get()
        if not f1 or not f2:
            messagebox.showwarning("Ops", "Selecione os dois arquivos!")
            return
        
        self.result_text.delete(1.0, tk.END)
        self.log("--- INICIANDO VALIDAÇÃO INTELIGENTE (V8) ---", "header")
        self.root.config(cursor="watch")

        try:
            # 1. Carregamento
            sep1 = self.get_delimiter(f1)
            sep2 = self.get_delimiter(f2)
            skip1 = self.auto_detect_header_row(f1, sep1)
            skip2 = self.auto_detect_header_row(f2, sep2)
            
            df1 = self.load_csv_safe(f1, skip1, sep1)
            df2 = self.load_csv_safe(f2, skip2, sep2)

            # 2. Normalização
            df1 = self.normalize_column_names(df1)
            df2 = self.normalize_column_names(df2)
            
            common = list(set(df1.columns) & set(df2.columns))
            
            if not common:
                self.log("\n❌ ERRO CRÍTICO: Nenhuma coluna em comum!", "critical")
                self.root.config(cursor="")
                return

            # 3. Limpeza
            for df in [df1, df2]:
                df.drop(columns=[c for c in df.columns if c not in common], inplace=True)
                self.smart_data_cleaning(df)

            # 4. Definição de Chaves
            num_cols = df1.select_dtypes(include=[np.number, 'float']).columns.tolist()
            num_cols = [c for c in num_cols if 'ID' not in c and 'DAY' not in c and 'NUM' not in c]
            
            text_cols = list(set(common) - set(num_cols))
            if not text_cols: text_cols = common
            
            self.log(f"Chaves de Junção: {text_cols}", "info")

            # --- Freio de Mão ---
            if df1.duplicated(subset=text_cols).sum() > 0:
                self.log("⚠️ Aviso: Duplicatas encontradas. Agrupando valores para comparação justa...", "warning")
                df1 = df1.groupby(text_cols)[num_cols].sum().reset_index()
                df2 = df2.groupby(text_cols)[num_cols].sum().reset_index()

            # 5. Cruzamento
            merged = pd.merge(df1, df2, on=text_cols, how='outer', suffixes=('_OLD', '_NEW'), indicator=True)
            
            matched_rows = merged[merged['_merge'] == 'both'].copy()
            only_old = merged[merged['_merge'] == 'left_only']
            only_new = merged[merged['_merge'] == 'right_only']
            
            total_old = len(df1)
            match_count = len(matched_rows)
            
            # 6. Validação de Valores e Explicação
            value_mismatches = 0
            failed_cols = []

            if match_count > 0 and num_cols:
                self.log("\n--- ANÁLISE DE DIVERGÊNCIAS ---", "header")
                for col in num_cols:
                    col_old = f"{col}_OLD" if f"{col}_OLD" in matched_rows.columns else col
                    col_new = f"{col}_NEW" if f"{col}_NEW" in matched_rows.columns else col
                    
                    if col_old != col_new:
                        val_old = matched_rows[col_old].sum()
                        # val_new = matched_rows[col_new].sum() # Unused variable
                        
                        matched_rows[f'diff_{col}'] = (matched_rows[col_old] - matched_rows[col_new]).abs()
                        bad_rows = matched_rows[matched_rows[f'diff_{col}'] > 1.0] 
                        diff_sum = matched_rows[f'diff_{col}'].sum() # Soma das diferenças absolutas
                        net_diff = matched_rows[col_new].sum() - matched_rows[col_old].sum() # Diferença líquida

                        if len(bad_rows) > 0:
                            value_mismatches += len(bad_rows)
                            failed_cols.append(col)
                            self.log(f"❌ Coluna '{col}': Divergência Líquida de {net_diff:,.2f}", "error")
                            
                            # --- NOVA EXPLICAÇÃO AUTOMÁTICA ---
                            explanation = self.explain_divergence(net_diff, val_old, len(bad_rows), col)
                            self.log(explanation, "explanation")
                        else:
                            self.log(f"✅ Coluna '{col}': Valores batem perfeitamente.", "success")

            # 7. Veredito
            self.log("\n--- VEREDITO FINAL ---", "header")
            coverage = (match_count / total_old * 100) if total_old > 0 else 0
            
            self.log(f"Cobertura de Linhas: {coverage:.1f}%")

            if coverage < 90:
                self.log("❌ REPROVADO: Baixa cobertura de dados.", "critical")
                self.log("   Explicação: O novo arquivo não tem a maioria das linhas do original.", "explanation")
            elif value_mismatches > 0:
                self.log(f"⚠️ APROVADO COM RESSALVAS: {len(failed_cols)} colunas com diferença.", "warning")
                self.log("   Verifique as explicações acima (Limpeza vs Erro).", "info")
            else:
                self.log("✅ APROVADO: Migração validada com sucesso.", "success")

            messagebox.showinfo("Fim", "Validação Concluída")

        except Exception as e:
            self.log(f"\nERRO: {e}", "critical")
            print(traceback.format_exc())
        finally:
            self.root.config(cursor="")

if __name__ == "__main__":
    root = tk.Tk()
    app = CSVComparatorApp(root)
    root.mainloop()