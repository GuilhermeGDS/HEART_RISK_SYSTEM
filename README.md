# Heart Risk System — Sistemas Inteligentes (IA/ML)

Projeto completo (nível portfólio) que inclui:
- Treinamento de modelo (RandomForest)
- API REST com FastAPI
- Cliente GUI (interface leiga-friendly)
- Docker (roda em qualquer máquina com Docker)
- Script de build para executável Windows (.exe) via PyInstaller

> **O modelo já está treinado e incluído** (`models/model.pkl`), então o professor pode rodar sem treinar.

## Execução rápida (Windows)
1. Duplo clique em `scripts/run_windows.bat`
2. Abra: http://127.0.0.1:8000/docs

## Execução (Mac/Linux)
```bash
bash scripts/run_linux_mac.sh
```
Abra: http://127.0.0.1:8000/docs

## Docker (universal)
```bash
docker compose up --build
```
Abra: http://127.0.0.1:8000/docs

## Treinar novamente (opcional)
- Windows: `scripts/train_windows.bat`
- Mac/Linux: `bash scripts/train_linux_mac.sh`

## Gerar executável Windows (.exe)
Rode: `scripts/build_exe_windows.bat`

O executável estará em:
`dist/HeartRiskSystem/HeartRiskSystem.exe`

> **Para enviar a alguém**, compacte e envie a pasta inteira `dist/HeartRiskSystem/`.

## Métricas do modelo (gerado aqui no pacote)
- Acurácia: 0.8778
- F1-score: 0.0435

## Observação
Ferramenta educacional. Não substitui avaliação médica.
