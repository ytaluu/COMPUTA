# VoltFlow — Engenharia Elétrica em Estado de Flow

**VoltFlow** é um workbench completo em **Python puro** (sem dependências externas obrigatórias) criado para **induzir, proteger e restaurar o estado de flow** na rotina da Engenharia Elétrica.

---

## Por que o VoltFlow funciona na Engenharia Elétrica?

- **Motor de Flow Adaptativo (Flowmodoro)**: Cronômetro progressivo calibrado para 5 perfis elétricos (*Esquemático & PCB*, *Cálculo & Dimensionamento*, *Simulação & Firmware*, *Bancada & Ensaio*, *Normas & Documentação*). Nunca interrompe no meio de um raciocínio complexo; calcula uma pausa proporcional ao encerrar e lembra descanso visual após blocos longos de CAD.
- **Bancada de Cálculo *In-Flow* (`ee_toolkit`)**: Cálculos elétricos essenciais integrados ao mesmo espaço de foco para evitar trocas de aba — com registro direto no caderno de sessão:
  - Lei de Ohm e Potência Monofásica / Trifásica ($P, Q, S, \cos\varphi$)
  - Correção de Fator de Potência (banco de capacitores em $\text{kVAr}$ e $\mu\text{F}$)
  - Divisor de tensão resistivo (com potência dissipada) e Associação série/paralelo
  - Constantes de tempo ($RC$, $L/R$) e frequência de corte / ressonância ($LC$)
  - Queda de tensão percentual ($\Delta V\%$) e dimensionamento rápido de condutores ($\text{mm}^2$)
  - Conversões rápidas: $\text{dBm} \leftrightarrow \text{mW}$, $\text{AWG} \leftrightarrow \text{mm}^2$, $\text{rad/s} \leftrightarrow \text{Hz}$
- **Escudo Cognitivo & Snapshot de Contexto**:
  - **Parking Lot** em 1 clique/comando para capturar pendências sem quebrar o foco.
  - **Snapshot de Retomada**: salva *Onde parei*, *Premissas elétricas ativas* ($V_{in}, I_{max}$, norma, folha) e *Próximo passo exato*.
  - **Registro de Interrupções**: mapeia ladrões de flow (falta de datasheet, interrupção em bancada, espera de simulação, escopo).
- **Telemetria de Flow (Csikszentmihalyi)**:
  - Classifica sessões em **Flow**, **Ansiedade**, **Tédio** ou **Apatia** cruzando *Desafio × Habilidade*.
  - Exporta automaticamente um **Diário Técnico em Markdown** da sessão.
- **Áudio Ambiente Procedural Offline**:
  - Gera ruído marrom e ruído rosa em WAV diretamente em Python puro para mascaramento sonoro sem distrações.
- **Três Interfaces Integradas**:
  1. **Web Workbench Local (`web`)**: Painel estilo instrumento de bancada servido por Python (`http://127.0.0.1:8765`).
  2. **Desktop Mini-HUD (`hud`)**: Janela flutuante *Always-On-Top* em Tkinter para ficar no canto sobre KiCad, AutoCAD, EPLAN ou LTspice.
  3. **CLI completa (`cli`)**: Fluxo direto pelo terminal.

---

## Como Executar

Sem precisar instalar nada além de Python 3.11+ (ex.: `python3.14` ou `python`):

```powershell
# No diretório flow-engenharia, defina PYTHONPATH=src ou execute via -m:
$env:PYTHONPATH = "src"

# 1. Abrir o Web Workbench completo (recomendado)
python -m voltflow web

# 2. Abrir o Mini-HUD flutuante em Tkinter
python -m voltflow hud

# 3. Usar pela CLI
python -m voltflow profiles
python -m voltflow start "Dimensionar barramento QGBT" --profile calculo --challenge 4 --skill 4 --clarity 5 --premises "380V trifasico, Ib=125A, NBR 5410"
python -m voltflow calc power --voltage 380 --current 125 --pf 0.85 --three-phase
python -m voltflow park "Confirmar corrente de curto-circuito no ponto de entrega"
python -m voltflow stop --where "Planilha de queda de tensao" --next "Validar disjuntor geral curva C" --flow-rating 5
python -m voltflow stats
```

## Executar os Testes

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```
