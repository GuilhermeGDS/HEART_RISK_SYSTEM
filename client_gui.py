import tkinter as tk
from tkinter import ttk, messagebox
import json
import urllib.request
import urllib.error


# -----------------------------
# HTTP helpers (SEM requests)
# -----------------------------
def http_post_json(url: str, payload: dict, timeout: int = 10) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body)
    except urllib.error.HTTPError as e:
        # 422, 500 etc — mostrar resposta real
        detail = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {e.code}:\n{detail}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Falha de conexão:\n{e}\n\nURL:\n{url}")


def parse_float(text: str, field_name: str) -> float:
    text = (text or "").strip().replace(",", ".")
    if not text:
        raise ValueError(f"Preencha: {field_name}")
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"Valor inválido em: {field_name}")


def clamp_int(v: float, mn: int, mx: int, field_name: str) -> int:
    iv = int(round(v))
    if iv < mn or iv > mx:
        raise ValueError(f"{field_name} deve estar entre {mn} e {mx}")
    return iv


def risk_band(prob: float) -> str:
    if prob < 0.30:
        return "Baixo"
    if prob < 0.60:
        return "Moderado"
    return "Alto"


# -----------------------------
# Tooltip simples
# -----------------------------
class ToolTip:
    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.tip = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, _=None):
        if self.tip:
            return
        x = self.widget.winfo_rootx() + 16
        y = self.widget.winfo_rooty() + 16
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            self.tip,
            text=self.text,
            justify="left",
            background="#333",
            foreground="white",
            relief="solid",
            borderwidth=1,
            font=("Arial", 9),
            padx=8,
            pady=6,
            wraplength=360,
        )
        lbl.pack()

    def hide(self, _=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


# -----------------------------
# GUI
# -----------------------------
class App:
    def __init__(self, root: tk.Tk, api_base: str, api_ok: bool):
        self.root = root
        self.api_base = api_base.rstrip("/")
        self.predict_url = self.api_base + "/predict"

        root.title("Heart Risk System (Demo)")
        root.geometry("980x660")
        root.minsize(980, 660)

        main = ttk.Frame(root, padding=14)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Predição de Risco Cardíaco (educacional)", font=("Arial", 16, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w"
        )

        status_text = "✅ API iniciada" if api_ok else "⚠️ API NÃO iniciou (verifique heart_risk_log.txt)"
        status_color = "green" if api_ok else "orange"

        ttk.Label(main, text=status_text, foreground=status_color).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(4, 10)
        )

        ttk.Label(
            main,
            text="Preencha os campos abaixo. Ao final, clique em “Calcular risco”.",
            foreground="gray",
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 12))

        form = ttk.LabelFrame(main, text="Dados do paciente", padding=12)
        form.grid(row=3, column=0, sticky="nsew", padx=(0, 12))

        result = ttk.LabelFrame(main, text="Resultado", padding=12)
        result.grid(row=3, column=1, sticky="nsew")

        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(3, weight=1)

        self.entries = {}
        self.combos = {}

        r = 0
        r = self.add_entry(form, r, "Idade", "age", "anos", "55", "Idade em anos.")
        r = self.add_combo(form, r, "Sexo", "sex",
                           {"Masculino": 1, "Feminino": 0},
                           "Masculino",
                           "Sexo biológico conforme cadastro/registro.")
        r = self.add_combo(form, r, "Tipo de dor no peito", "cp",
                           {"Angina típica": 0, "Angina atípica": 1, "Dor não-anginosa": 2, "Assintomático": 3},
                           "Angina típica",
                           "Classificação usada no dataset (0 a 3).")

        r = self.add_entry(form, r, "Pressão arterial em repouso", "trestbps", "mmHg", "140",
                           "Pressão sistólica em repouso.")
        r = self.add_entry(form, r, "Colesterol total", "chol", "mg/dL", "250",
                           "Colesterol sérico total.")
        r = self.add_combo(form, r, "Glicemia em jejum alta?", "fbs",
                           {"Não (≤120 mg/dL)": 0, "Sim (>120 mg/dL)": 1},
                           "Não (≤120 mg/dL)",
                           "Se glicemia em jejum > 120 mg/dL, marque SIM.")
        r = self.add_combo(form, r, "ECG em repouso", "restecg",
                           {"Normal": 0, "Alteração ST-T": 1, "Hipertrofia ventricular (provável)": 2},
                           "Normal",
                           "Categoria do ECG em repouso (0 a 2).")
        r = self.add_entry(form, r, "Frequência cardíaca máxima no esforço", "thalach", "bpm", "150",
                           "Frequência cardíaca máxima atingida no teste.")
        r = self.add_combo(form, r, "Angina induzida por exercício?", "exang",
                           {"Não": 0, "Sim": 1},
                           "Não",
                           "Dor no peito provocada durante esforço.")
        r = self.add_entry(form, r, "Oldpeak (depressão ST)", "oldpeak", "", "1.2",
                           "Diferença do segmento ST no esforço (valor numérico).")
        r = self.add_combo(form, r, "Inclinação do ST no esforço", "slope",
                           {"Ascendente": 0, "Plana": 1, "Descendente": 2},
                           "Descendente",
                           "Inclinação do segmento ST durante o esforço (0 a 2).")
        r = self.add_entry(form, r, "Número de vasos principais (0 a 3)", "ca", "", "0",
                           "Número de vasos principais (0–3).")
        r = self.add_combo(form, r, "Exame Thal", "thal",
                           {"Normal": 2, "Defeito fixo": 1, "Defeito reversível": 3},
                           "Normal",
                           "Categoria do exame Thal (conforme dataset).")

        btns = ttk.Frame(form)
        btns.grid(row=r, column=0, columnspan=4, sticky="w", pady=(14, 0))
        ttk.Button(btns, text="Calcular risco", command=self.predict).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(btns, text="Carregar exemplo", command=self.load_example).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(btns, text="Limpar", command=self.clear).grid(row=0, column=2)

        # RESULT PANEL
        self.headline = ttk.Label(result, text="Aguardando preenchimento...", font=("Arial", 12, "bold"), wraplength=340)
        self.headline.pack(anchor="w", pady=(0, 8))

        self.prob_label = ttk.Label(result, text="Probabilidade: -")
        self.prob_label.pack(anchor="w")

        self.band_label = ttk.Label(result, text="Nível: -")
        self.band_label.pack(anchor="w", pady=(0, 10))

        ttk.Label(result, text="Indicador (0% a 100%)", foreground="gray").pack(anchor="w")
        self.bar = ttk.Progressbar(result, orient="horizontal", length=340, mode="determinate", maximum=100)
        self.bar.pack(anchor="w", pady=(4, 12))

        ttk.Label(result, text="Explicação (linguagem simples)", foreground="gray").pack(anchor="w")
        self.explain = tk.Text(result, height=10, wrap="word")
        self.explain.pack(fill="x", pady=(4, 10))
        self.set_text(self.explain, "Ferramenta educacional. Não substitui avaliação médica.")
        self.explain.config(state="disabled")

        ttk.Label(result, text="URL usada:", foreground="gray").pack(anchor="w", pady=(8, 0))
        ttk.Label(result, text=self.predict_url, foreground="gray", wraplength=340).pack(anchor="w")

    def add_entry(self, parent, row, label, key, unit, default, help_text):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=6)
        ent = ttk.Entry(parent, width=22)
        ent.grid(row=row, column=1, sticky="w", pady=6)
        ent.insert(0, default)
        self.entries[key] = ent

        ttk.Label(parent, text=unit, foreground="gray").grid(row=row, column=2, sticky="w", padx=(8, 0), pady=6)

        info = ttk.Label(parent, text=" ?", foreground="gray")
        info.grid(row=row, column=3, sticky="w", padx=(8, 0), pady=6)
        ToolTip(info, help_text)
        return row + 1

    def add_combo(self, parent, row, label, key, options_map, default_label, help_text):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=6)
        cb = ttk.Combobox(parent, state="readonly", values=list(options_map.keys()), width=30)
        cb.grid(row=row, column=1, sticky="w", pady=6, columnspan=2)
        cb.set(default_label)
        self.combos[key] = (cb, options_map)

        info = ttk.Label(parent, text=" ?", foreground="gray")
        info.grid(row=row, column=3, sticky="w", padx=(8, 0), pady=6)
        ToolTip(info, help_text)
        return row + 1

    def set_text(self, widget: tk.Text, text: str):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", text)
        widget.config(state="disabled")

    def build_payload(self):
        age = clamp_int(parse_float(self.entries["age"].get(), "Idade"), 1, 120, "Idade")
        trestbps = clamp_int(parse_float(self.entries["trestbps"].get(), "Pressão"), 50, 300, "Pressão")
        chol = clamp_int(parse_float(self.entries["chol"].get(), "Colesterol"), 50, 800, "Colesterol")
        thalach = clamp_int(parse_float(self.entries["thalach"].get(), "FC máxima"), 40, 250, "FC máxima")
        oldpeak = parse_float(self.entries["oldpeak"].get(), "Oldpeak")
        ca = clamp_int(parse_float(self.entries["ca"].get(), "Vasos (ca)"), 0, 3, "Vasos (ca)")

        def code(k):
            cb, mp = self.combos[k]
            return int(mp[cb.get()])

        return {
            "age": float(age),
            "sex": float(code("sex")),
            "cp": float(code("cp")),
            "trestbps": float(trestbps),
            "chol": float(chol),
            "fbs": float(code("fbs")),
            "restecg": float(code("restecg")),
            "thalach": float(thalach),
            "exang": float(code("exang")),
            "oldpeak": float(oldpeak),
            "slope": float(code("slope")),
            "ca": float(ca),
            "thal": float(code("thal")),
        }

    def predict(self):
        try:
            payload = self.build_payload()
            data = http_post_json(self.predict_url, payload, timeout=10)

            pred = int(data.get("prediction", 0))
            prob = float(data.get("probability", 0.0))
            band = risk_band(prob)

            self.prob_label.config(text=f"Probabilidade: {prob:.1%}")
            self.band_label.config(text=f"Nível: {band}")
            self.bar["value"] = int(prob * 100)

            if pred == 1:
                self.headline.config(text="Resultado: POSSÍVEL RISCO (triagem)")
                self.set_text(
                    self.explain,
                    "O sistema encontrou padrões parecidos com casos de risco.\n\n"
                    "Isso NÃO é diagnóstico.\n"
                    "Se houver sintomas ou dúvida, procure avaliação profissional."
                )
            else:
                self.headline.config(text="Resultado: BAIXA PROBABILIDADE (triagem)")
                self.set_text(
                    self.explain,
                    "O sistema não encontrou padrões fortes de risco.\n\n"
                    "Isso NÃO garante ausência de doença.\n"
                    "Se houver sintomas ou dúvida, procure avaliação profissional."
                )

        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def load_example(self):
        self.entries["age"].delete(0, "end"); self.entries["age"].insert(0, "55")
        self.entries["trestbps"].delete(0, "end"); self.entries["trestbps"].insert(0, "140")
        self.entries["chol"].delete(0, "end"); self.entries["chol"].insert(0, "250")
        self.entries["thalach"].delete(0, "end"); self.entries["thalach"].insert(0, "150")
        self.entries["oldpeak"].delete(0, "end"); self.entries["oldpeak"].insert(0, "1.2")
        self.entries["ca"].delete(0, "end"); self.entries["ca"].insert(0, "0")

        self.combos["sex"][0].set("Masculino")
        self.combos["cp"][0].set("Angina típica")
        self.combos["fbs"][0].set("Não (≤120 mg/dL)")
        self.combos["restecg"][0].set("Alteração ST-T")
        self.combos["exang"][0].set("Não")
        self.combos["slope"][0].set("Descendente")
        self.combos["thal"][0].set("Normal")

    def clear(self):
        for k in ["age", "trestbps", "chol", "thalach", "oldpeak", "ca"]:
            self.entries[k].delete(0, "end")

        self.combos["sex"][0].set("Masculino")
        self.combos["cp"][0].set("Angina típica")
        self.combos["fbs"][0].set("Não (≤120 mg/dL)")
        self.combos["restecg"][0].set("Normal")
        self.combos["exang"][0].set("Não")
        self.combos["slope"][0].set("Ascendente")
        self.combos["thal"][0].set("Normal")

        self.headline.config(text="Aguardando preenchimento...")
        self.prob_label.config(text="Probabilidade: -")
        self.band_label.config(text="Nível: -")
        self.bar["value"] = 0
        self.set_text(self.explain, "Ferramenta educacional. Não substitui avaliação médica.")


def main(api_base="http://127.0.0.1:8000", api_ok=True):
    root = tk.Tk()
    App(root, api_base=api_base, api_ok=api_ok)
    root.mainloop()


if __name__ == "__main__":
    main()
