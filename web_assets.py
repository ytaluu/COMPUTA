"""Template HTML/CSS/JS do VoltFlow Web Workbench servido pelo servidor Python."""

WORKBENCH_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>VoltFlow — Workbench de Flow para Engenharia Elétrica</title>
  <style>
    :root {
      --bg: #0b1016;
      --bg-grid: rgba(56, 189, 248, 0.03);
      --panel: #121a24;
      --panel-alt: #172230;
      --border: #223042;
      --text: #e6edf5;
      --muted: #8ea3b8;
      --cyan: #38bdf8;
      --amber: #f59e0b;
      --green: #22c55e;
      --red: #ef4444;
      --mono: "JetBrains Mono", "Fira Code", Consolas, monospace;
      --sans: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: var(--sans);
      color: var(--text);
      background-color: var(--bg);
      background-image:
        linear-gradient(to right, var(--bg-grid) 1px, transparent 1px),
        linear-gradient(to bottom, var(--bg-grid) 1px, transparent 1px);
      background-size: 32px 32px;
      min-height: 100vh;
    }
    header {
      background: rgba(11, 16, 22, 0.94);
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 20;
      backdrop-filter: blur(10px);
    }
    .header-inner {
      max-width: 920px;
      margin: 0 auto;
      padding: 12px 20px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .brand-badge {
      width: 34px;
      height: 34px;
      border-radius: 9px;
      background: linear-gradient(135deg, rgba(56,189,248,0.2), rgba(245,158,11,0.18));
      border: 1px solid var(--cyan);
      display: grid;
      place-items: center;
      font-family: var(--mono);
      font-weight: 700;
      font-size: 0.92rem;
      color: var(--cyan);
    }
    .brand h1 {
      margin: 0;
      font-size: 1rem;
      letter-spacing: 0.02em;
    }
    .brand small {
      display: block;
      color: var(--muted);
      font-size: 0.74rem;
    }
    .header-right {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .nav-bar {
      max-width: 920px;
      margin: 0 auto;
      padding: 0 20px 12px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .nav-btn {
      flex: 1 1 150px;
      padding: 10px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--panel);
      color: var(--muted);
      font-weight: 600;
      font-size: 0.86rem;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .nav-btn:hover {
      border-color: var(--cyan);
      color: var(--text);
    }
    .nav-btn.active {
      background: rgba(56, 189, 248, 0.14);
      border-color: var(--cyan);
      color: var(--cyan);
    }
    .container {
      max-width: 920px;
      margin: 0 auto;
      padding: 24px 20px 44px;
      display: grid;
      gap: 18px;
    }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .card-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 12px;
    }
    .card-header h2 {
      margin: 0;
      font-size: 0.96rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--cyan);
    }
    .resume-banner {
      background: linear-gradient(90deg, rgba(245,158,11,0.11), rgba(56,189,248,0.06));
      border: 1px solid rgba(245,158,11,0.4);
      border-radius: 12px;
      padding: 14px 16px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }
    .pill {
      font-family: var(--mono);
      font-size: 0.74rem;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--panel-alt);
      color: var(--muted);
    }
    .pill.live { border-color: var(--green); color: var(--green); }
    .pill.warn { border-color: var(--amber); color: var(--amber); }

    label {
      display: block;
      font-size: 0.8rem;
      color: var(--muted);
      margin-bottom: 5px;
    }
    input, select, textarea {
      width: 100%;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      font-family: inherit;
      font-size: 0.92rem;
    }
    input:focus, select:focus, textarea:focus {
      outline: none;
      border-color: var(--cyan);
    }
    .row {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 12px;
    }
    button {
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--panel-alt);
      color: var(--text);
      border-radius: 8px;
      padding: 9px 14px;
      font-weight: 600;
      font-size: 0.85rem;
      transition: border-color 0.15s, transform 0.05s, background 0.15s;
    }
    button:hover { border-color: var(--cyan); }
    button:active { transform: translateY(1px); }
    button.primary {
      background: rgba(56, 189, 248, 0.16);
      border-color: var(--cyan);
      color: var(--cyan);
    }
    button.amber {
      background: rgba(245, 158, 11, 0.16);
      border-color: var(--amber);
      color: var(--amber);
    }
    button.danger {
      background: rgba(239, 68, 68, 0.14);
      border-color: var(--red);
      color: #fca5a5;
    }
    button.active-tab {
      background: rgba(56, 189, 248, 0.2);
      border-color: var(--cyan);
      color: var(--cyan);
    }
    .focus-center {
      text-align: center;
      padding: 18px 10px;
      background: rgba(11, 16, 22, 0.55);
      border: 1px solid var(--border);
      border-radius: 12px;
    }
    .timer-display {
      font-family: var(--mono);
      font-size: 4rem;
      font-weight: 700;
      letter-spacing: 0.05em;
      color: var(--green);
      text-shadow: 0 0 22px rgba(34, 197, 94, 0.22);
      line-height: 1.1;
      margin: 8px 0;
    }
    .checklist {
      margin: 0;
      padding-left: 18px;
      color: var(--muted);
      font-size: 0.85rem;
      display: grid;
      gap: 5px;
    }
    .guidance-box {
      padding: 11px 14px;
      border-radius: 8px;
      background: rgba(56, 189, 248, 0.07);
      border-left: 3px solid var(--cyan);
      font-size: 0.86rem;
      color: var(--text);
    }
    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 7px;
    }
    .subpanel {
      background: rgba(11, 16, 22, 0.55);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      display: grid;
      gap: 10px;
    }
    .calc-result {
      font-family: var(--mono);
      background: var(--bg);
      border: 1px solid var(--border);
      border-left: 3px solid var(--amber);
      border-radius: 8px;
      padding: 12px 14px;
      font-size: 0.86rem;
      white-space: pre-wrap;
    }
    .list {
      display: grid;
      gap: 8px;
      max-height: 280px;
      overflow-y: auto;
    }
    .list-item {
      background: var(--panel-alt);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 12px;
      font-size: 0.86rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .list-item.done { opacity: 0.55; text-decoration: line-through; }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 12px;
    }
    .kpi {
      background: var(--panel-alt);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
    }
    .kpi .val {
      font-family: var(--mono);
      font-size: 1.5rem;
      font-weight: 700;
      color: var(--cyan);
    }
    .kpi .lbl { font-size: 0.78rem; color: var(--muted); }
    .telemetry-split {
      display: grid;
      grid-template-columns: 340px 1fr;
      gap: 18px;
      align-items: start;
    }
    @media (max-width: 780px) {
      .telemetry-split { grid-template-columns: 1fr; }
      .timer-display { font-size: 3rem; }
    }
    .muted { color: var(--muted); font-size: 0.84rem; }
    .mono { font-family: var(--mono); }
    .hidden { display: none !important; }
    .toast {
      position: fixed;
      right: 20px;
      bottom: 20px;
      background: var(--panel-alt);
      border: 1px solid var(--cyan);
      color: var(--text);
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 0.86rem;
      z-index: 50;
      box-shadow: 0 10px 30px rgba(0,0,0,0.45);
    }
  </style>
</head>
<body>
  <header>
    <div class="header-inner">
      <div class="brand">
        <div class="brand-badge">VΦ</div>
        <div>
          <h1>VoltFlow Workbench</h1>
          <small>Engenharia Elétrica em Estado de Flow</small>
        </div>
      </div>
      <div class="header-right">
        <span class="pill" id="header-status">Standby</span>
        <button id="btn-brown" onclick="toggleAudio('brown')">Ruído Marrom</button>
        <button id="btn-pink" onclick="toggleAudio('pink')">Ruído Rosa</button>
        <button id="btn-hud" onclick="openHud()" title="Atalho: tecla H">Mini-HUD (H)</button>
        <audio id="noise-player" loop class="hidden"></audio>
      </div>
    </div>
    <nav class="nav-bar" aria-label="Blocos do VoltFlow">
      <button class="nav-btn active" data-view="focus" onclick="switchView('focus')">1. Foco (Flowmodoro)</button>
      <button class="nav-btn" data-view="calc" onclick="switchView('calc')">2. Bancada Elétrica</button>
      <button class="nav-btn" data-view="shield" onclick="switchView('shield')">3. Parking Lot &amp; Notas <span class="pill" id="nav-park-badge">0</span></button>
      <button class="nav-btn" data-view="telemetry" onclick="switchView('telemetry')">4. Telemetria</button>
      <button class="nav-btn" data-view="vision" onclick="switchView('vision')">5. Câmera Flow <span class="pill" id="nav-cam-badge">OFF</span></button>
    </nav>
  </header>

  <main class="container">
    <!-- BLOCO 1: FOCO (FLOWMODORO) -->
    <section id="view-focus" class="card">
      <div class="card-header">
        <h2>Motor de Flow (Flowmodoro)</h2>
        <span id="profile-pill" class="pill">Perfil Elétrico</span>
      </div>

      <div id="resume-banner" class="resume-banner hidden">
        <div>
          <strong style="color:var(--amber)">Snapshot de Retomada</strong>
          <div id="resume-text" class="muted" style="margin-top:4px"></div>
        </div>
        <div style="display:flex; gap:8px;">
          <button class="amber" onclick="prefillFromSnapshot()">Usar Próximo Passo</button>
          <button onclick="exportSession(lastCompletedId)">Diário .md</button>
        </div>
      </div>

      <!-- MODO PREPARAÇÃO -->
      <div id="start-panel">
        <div style="display:grid; gap:12px;">
          <div>
            <label for="inp-title">Foco Único da Sessão (critério de pronto claro)</label>
            <input id="inp-title" placeholder="Ex.: Dimensionar alimentador QGBT e checar ΔV%" />
          </div>
          <div class="row">
            <div>
              <label for="inp-profile">Perfil Elétrico</label>
              <select id="inp-profile" onchange="updateChecklist()"></select>
            </div>
            <div>
              <label for="inp-premises">Premissas Ativas (V, I, norma)</label>
              <input id="inp-premises" placeholder="Ex.: 380V 3φ, Ib=85A, NBR 5410" />
            </div>
          </div>
          <div class="row">
            <div>
              <label for="inp-challenge">Desafio (1–5)</label>
              <input id="inp-challenge" type="number" min="1" max="5" value="4" onchange="previewGuidance()" />
            </div>
            <div>
              <label for="inp-skill">Habilidade (1–5)</label>
              <input id="inp-skill" type="number" min="1" max="5" value="4" onchange="previewGuidance()" />
            </div>
            <div>
              <label for="inp-clarity">Clareza Técnica (1–5)</label>
              <input id="inp-clarity" type="number" min="1" max="5" value="4" onchange="previewGuidance()" />
            </div>
          </div>
          <div class="guidance-box" id="entry-guidance"></div>
          <details>
            <summary class="muted" style="cursor:pointer;">Ver checklist pré-voo do perfil</summary>
            <ul class="checklist" id="preflight-list" style="margin-top:8px;"></ul>
          </details>
          <button class="primary" style="padding:12px;" onclick="startSession()">Iniciar Imersão (Flowmodoro)</button>
        </div>
      </div>

      <!-- MODO SESSÃO ATIVA (LIMPO E ZEN) -->
      <div id="active-panel" class="hidden" style="display:grid; gap:14px;">
        <div class="focus-center">
          <span id="eye-pill" class="pill live">Carga visual OK</span>
          <div id="active-title" style="font-size:1.18rem; font-weight:700; margin-top:10px;"></div>
          <div id="active-premises" class="muted mono" style="margin-top:4px;"></div>
          <div class="timer-display" id="timer-clock">00:00</div>
          <div class="mono muted" id="break-preview">Pausa proporcional: 0.0 min</div>
        </div>

        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <input id="inp-note" style="flex:1 1 240px;" placeholder="Captura rápida na sessão (Enter salva nota de bancada)" onkeydown="if(event.key==='Enter') addNote()" />
          <button onclick="addNote()">Salvar Nota</button>
          <button class="amber" onclick="quickParkFromFocus()">Enviar p/ Parking Lot</button>
        </div>

        <div style="display:flex; gap:10px; justify-content:space-between; flex-wrap:wrap;">
          <button onclick="togglePanel('interrupt-drawer')">Registrar Quebra de Flow</button>
          <button class="danger" onclick="togglePanel('stop-drawer')">Encerrar Sessão…</button>
        </div>

        <div id="interrupt-drawer" class="subpanel hidden">
          <label>Selecione o motivo da quebra de foco:</label>
          <div class="tabs" id="interruption-buttons"></div>
        </div>

        <div id="stop-drawer" class="subpanel hidden">
          <strong style="font-size:0.88rem; color:var(--amber);">Encerrar Sessão &amp; Salvar Snapshot Mental</strong>
          <div class="row">
            <div>
              <label for="stop-where">Onde parei</label>
              <input id="stop-where" placeholder="Ex.: folha 3 / malha PI" />
            </div>
            <div>
              <label for="stop-next">Próximo passo exato</label>
              <input id="stop-next" placeholder="Ex.: validar queda de tensão" />
            </div>
          </div>
          <div class="row">
            <div>
              <label for="stop-blocker">Bloqueio atual (opcional)</label>
              <input id="stop-blocker" placeholder="Ex.: aguardando datasheet" />
            </div>
            <div>
              <label for="stop-rating">Avaliação de Flow</label>
              <select id="stop-rating">
                <option value="5">Flow 5/5 — Imersão total</option>
                <option value="4" selected>Flow 4/5 — Bom ritmo</option>
                <option value="3">Flow 3/5 — Moderado</option>
                <option value="2">Flow 2/5 — Fragmentado</option>
                <option value="1">Flow 1/5 — Travado</option>
              </select>
            </div>
          </div>
          <button class="danger" onclick="stopSession()">Confirmar Encerramento e Calcular Pausa</button>
        </div>
      </div>
    </section>

    <!-- BLOCO 2: BANCADA ELÉTRICA IN-FLOW -->
    <section id="view-calc" class="card hidden">
      <div class="card-header">
        <h2>Bancada Elétrica In-Flow</h2>
        <span class="pill">Log automático na sessão</span>
      </div>
      <div class="tabs" id="calc-tabs">
        <button class="active-tab" onclick="selectCalc('ohm', this)">Lei de Ohm</button>
        <button onclick="selectCalc('ac_power', this)">Potência CA</button>
        <button onclick="selectCalc('pfc', this)">Correção FP</button>
        <button onclick="selectCalc('divider', this)">Divisor</button>
        <button onclick="selectCalc('rc_rl', this)">RC / RL / LC</button>
        <button onclick="selectCalc('voltage_drop', this)">Queda ΔV%</button>
        <button onclick="selectCalc('convert', this)">Conversões</button>
      </div>

      <div id="calc-form-area"></div>
      <div id="calc-output" class="calc-result">Escolha uma calculadora acima e execute sem sair do fluxo.</div>

      <div>
        <label>Últimos Cálculos Registrados</label>
        <div id="calc-history" class="list" style="max-height:200px;"></div>
      </div>
    </section>

    <!-- BLOCO 3: ESCUDO COGNITIVO (PARKING LOT & NOTAS) -->
    <section id="view-shield" class="card hidden">
      <div class="card-header">
        <h2>Parking Lot &amp; Caderno de Bancada</h2>
        <span id="parking-count" class="pill">0 pendentes</span>
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap;">
        <input id="inp-parking" style="flex:1 1 240px;" placeholder="Capturar pendência, datasheet ou compra..." onkeydown="if(event.key==='Enter') addParking()" />
        <select id="inp-parking-cat" style="max-width:150px;">
          <option value="pendencia">Pendência</option>
          <option value="datasheet">Datasheet</option>
          <option value="compra">Componente</option>
          <option value="duvida">Dúvida</option>
        </select>
        <button class="primary" onclick="addParking()">Capturar</button>
      </div>
      <div id="parking-list" class="list"></div>

      <div id="notes-section" class="hidden" style="border-top:1px solid var(--border); padding-top:14px;">
        <label>Anotações de Bancada da Sessão Ativa</label>
        <div id="notes-list" class="list" style="max-height:180px;"></div>
      </div>
    </section>

    <!-- BLOCO 4: TELEMETRIA DE FLOW -->
    <section id="view-telemetry" class="card hidden">
      <div class="card-header">
        <h2>Telemetria de Flow (Csikszentmihalyi)</h2>
        <span class="pill" id="peak-hour-pill">Pico: —</span>
      </div>
      <div class="kpi-grid">
        <div class="kpi"><div class="val" id="kpi-sessions">0</div><div class="lbl">Sessões concluídas</div></div>
        <div class="kpi"><div class="val" id="kpi-minutes">0</div><div class="lbl">Minutos em foco</div></div>
        <div class="kpi"><div class="val" id="kpi-flow-rate">0%</div><div class="lbl">Taxa no quadrante Flow</div></div>
        <div class="kpi"><div class="val" id="kpi-rating">—</div><div class="lbl">Flow médio (1–5)</div></div>
        <div class="kpi"><div class="val" id="kpi-hybrid">—</div><div class="lbl">Índice Híbrido (Câmera)</div></div>
      </div>
      <div class="telemetry-split">
        <div style="display:grid; gap:12px;">
          <div id="quadrant-svg-wrap"></div>
          <div id="camera-chart-wrap"></div>
        </div>
        <div style="display:grid; gap:12px;">
          <div>
            <label>Diagnóstico &amp; Recomendações</label>
            <div id="telemetry-tips" class="list" style="max-height:170px;"></div>
          </div>
          <div>
            <label>Histórico Recente (Exportar Diário Markdown)</label>
            <div id="session-history" class="list" style="max-height:170px;"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- BLOCO 5: CÂMERA FLOW (OPCIONAL & 100% LOCAL) -->
    <section id="view-vision" class="card hidden">
      <div class="card-header">
        <h2>Câmera Flow (Sensor Complementar Local)</h2>
        <span class="pill live">100% Local · Sem gravação de vídeo</span>
      </div>
      <div class="guidance-box">
        A câmera analisa apenas presença na tela/bancada, estabilidade motora e sinais proxy de fadiga visual localmente no navegador. Nenhuma imagem é armazenada ou enviada.
      </div>
      <div class="telemetry-split">
        <div style="display:grid; gap:10px;">
          <video id="cam-video" autoplay muted playsinline style="width:100%; max-width:340px; border-radius:10px; border:1px solid var(--border); background:#0b1016;"></video>
          <canvas id="cam-canvas" width="160" height="120" class="hidden"></canvas>
          <div style="display:flex; gap:8px;">
            <button id="btn-cam-start" class="primary" style="flex:1;" onclick="startCameraSensor()">Ativar Câmera</button>
            <button id="btn-cam-stop" class="danger hidden" style="flex:1;" onclick="stopCameraSensor()">Parar Câmera</button>
          </div>
        </div>
        <div style="display:grid; gap:12px;">
          <div class="kpi-grid">
            <div class="kpi"><div class="val" id="cam-state">—</div><div class="lbl">Estado momentâneo</div></div>
            <div class="kpi"><div class="val" id="cam-presence">—</div><div class="lbl">Presença</div></div>
            <div class="kpi"><div class="val" id="cam-attention">—</div><div class="lbl">Atenção / Estabilidade</div></div>
            <div class="kpi"><div class="val" id="cam-fatigue">—</div><div class="lbl">Fadiga estimada</div></div>
          </div>
          <div id="cam-recommendation" class="calc-result">Câmera desativada. Clique em "Ativar Câmera" para iniciar o monitoramento complementar.</div>
        </div>
      </div>
    </section>
  </main>

  <div id="toast" class="toast hidden"></div>

  <script>
    let appState = null;
    let activeView = 'focus';
    let activeCalc = 'ohm';
    let lastCompletedId = null;
    let currentAudioKind = null;
    let timerInterval = null;
    let liveElapsed = 0;

    const VIEW_IDS = ['focus', 'calc', 'shield', 'telemetry', 'vision'];
    let camStream = null;
    let camLoopTimer = null;
    let camPrevFrame = null;
    let camTickCount = 0;
    let camFaceDetector = ('FaceDetector' in window) ? new window.FaceDetector({ fastMode: true, maxDetectedFaces: 1 }) : null;

    const CALC_FORMS = {
      ohm: `
        <div class="row">
          <div><label>Tensão V (vazio para calcular)</label><input id="c-v" type="number" step="any" placeholder="Ex.: 24" /></div>
          <div><label>Corrente A</label><input id="c-i" type="number" step="any" placeholder="Ex.: 2.5" /></div>
          <div><label>Resistência Ω</label><input id="c-r" type="number" step="any" placeholder="Ex.: 10" /></div>
        </div>
        <button class="primary" style="margin-top:10px;" onclick="runCalc('ohm')">Calcular Lei de Ohm</button>`,
      ac_power: `
        <div class="row">
          <div><label>Tensão (V)</label><input id="c-v" type="number" step="any" value="380" /></div>
          <div><label>Corrente (A)</label><input id="c-i" type="number" step="any" value="50" /></div>
          <div><label>Fator de Potência</label><input id="c-pf" type="number" step="0.01" min="0.01" max="1" value="0.85" /></div>
          <div><label>Sistema</label><select id="c-3ph"><option value="true" selected>Trifásico</option><option value="false">Monofásico</option></select></div>
        </div>
        <button class="primary" style="margin-top:10px;" onclick="runCalc('ac_power')">Calcular P / Q / S</button>`,
      pfc: `
        <div class="row">
          <div><label>Potência Ativa (kW)</label><input id="c-p" type="number" step="any" value="75" /></div>
          <div><label>FP Inicial</label><input id="c-pfi" type="number" step="0.01" value="0.78" /></div>
          <div><label>FP Desejado</label><input id="c-pft" type="number" step="0.01" value="0.95" /></div>
          <div><label>Tensão (V)</label><input id="c-v" type="number" step="any" value="380" /></div>
          <div><label>Sistema</label><select id="c-3ph"><option value="true" selected>Trifásico</option><option value="false">Monofásico</option></select></div>
        </div>
        <button class="primary" style="margin-top:10px;" onclick="runCalc('pfc')">Dimensionar Capacitores</button>`,
      divider: `
        <div class="row">
          <div><label>Vin (V)</label><input id="c-vin" type="number" step="any" value="12" /></div>
          <div><label>R1 (Ω)</label><input id="c-r1" type="number" step="any" value="10000" /></div>
          <div><label>R2 (Ω)</label><input id="c-r2" type="number" step="any" value="3300" /></div>
          <div><label>Carga R_L (Ω, opcional)</label><input id="c-rl" type="number" step="any" placeholder="Opcional" /></div>
        </div>
        <button class="primary" style="margin-top:10px;" onclick="runCalc('divider')">Calcular Divisor</button>`,
      rc_rl: `
        <div class="row">
          <div><label>Resistência R (Ω)</label><input id="c-r" type="number" step="any" value="1000" /></div>
          <div><label>Capacitância (µF, opc.)</label><input id="c-c" type="number" step="any" value="0.1" /></div>
          <div><label>Indutância (mH, opc.)</label><input id="c-l" type="number" step="any" placeholder="Opcional" /></div>
        </div>
        <button class="primary" style="margin-top:10px;" onclick="runCalc('rc_rl')">Calcular τ / fc / f0</button>`,
      voltage_drop: `
        <div class="row">
          <div><label>Corrente (A)</label><input id="c-i" type="number" step="any" value="40" /></div>
          <div><label>Distância (m)</label><input id="c-len" type="number" step="any" value="65" /></div>
          <div><label>Tensão (V)</label><input id="c-v" type="number" step="any" value="220" /></div>
          <div><label>Seção (mm²)</label><input id="c-sec" type="number" step="any" value="6" /></div>
          <div><label>Material</label><select id="c-mat"><option value="cobre" selected>Cobre</option><option value="aluminio">Alumínio</option></select></div>
          <div><label>Sistema</label><select id="c-3ph"><option value="true" selected>Trifásico</option><option value="false">Monofásico</option></select></div>
        </div>
        <button class="primary" style="margin-top:10px;" onclick="runCalc('voltage_drop')">Calcular Queda ΔV%</button>`,
      convert: `
        <div class="row">
          <div><label>Conversão</label>
            <select id="c-kind">
              <option value="dbm_to_mw">dBm → mW</option>
              <option value="mw_to_dbm">mW → dBm</option>
              <option value="awg_to_mm2">AWG → mm²</option>
              <option value="mm2_to_awg">mm² → AWG</option>
              <option value="hz_to_rads">Hz → rad/s</option>
              <option value="rads_to_hz">rad/s → Hz</option>
            </select>
          </div>
          <div><label>Valor</label><input id="c-val" type="number" step="any" value="20" /></div>
        </div>
        <button class="primary" style="margin-top:10px;" onclick="runCalc('convert')">Converter</button>`,
    };

    function switchView(view) {
      activeView = view;
      VIEW_IDS.forEach(v => {
        document.getElementById(`view-${v}`).classList.toggle('hidden', v !== view);
      });
      document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.view === view);
      });
    }

    function togglePanel(id) {
      document.getElementById(id).classList.toggle('hidden');
    }

    function showToast(msg) {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.classList.remove('hidden');
      setTimeout(() => el.classList.add('hidden'), 3200);
    }

    async function api(path, method='GET', body=null) {
      const opts = { method, headers: {} };
      if (body !== null) {
        opts.headers['Content-Type'] = 'application/json';
        opts.body = JSON.stringify(body);
      }
      const res = await fetch(path, opts);
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Erro na operação');
      return data;
    }

    function fmtClock(sec) {
      const h = Math.floor(sec / 3600);
      const m = Math.floor((sec % 3600) / 60);
      const s = sec % 60;
      const pad = n => String(n).padStart(2, '0');
      return h > 0 ? `${pad(h)}:${pad(m)}:${pad(s)}` : `${pad(m)}:${pad(s)}`;
    }

    function selectCalc(kind, btn) {
      activeCalc = kind;
      document.querySelectorAll('#calc-tabs button').forEach(b => b.classList.remove('active-tab'));
      if (btn) btn.classList.add('active-tab');
      document.getElementById('calc-form-area').innerHTML = CALC_FORMS[kind];
    }

    function numOrNull(id) {
      const v = document.getElementById(id)?.value;
      return v === undefined || v === '' ? null : Number(v);
    }

    async function runCalc(kind) {
      try {
        let payload = {};
        if (kind === 'ohm') {
          payload = { voltage: numOrNull('c-v'), current: numOrNull('c-i'), resistance: numOrNull('c-r') };
        } else if (kind === 'ac_power') {
          payload = {
            voltage: Number(document.getElementById('c-v').value),
            current: Number(document.getElementById('c-i').value),
            power_factor: Number(document.getElementById('c-pf').value),
            three_phase: document.getElementById('c-3ph').value === 'true',
          };
        } else if (kind === 'pfc') {
          payload = {
            active_power_kw: Number(document.getElementById('c-p').value),
            pf_initial: Number(document.getElementById('c-pfi').value),
            pf_target: Number(document.getElementById('c-pft').value),
            voltage_v: Number(document.getElementById('c-v').value),
            three_phase: document.getElementById('c-3ph').value === 'true',
          };
        } else if (kind === 'divider') {
          payload = {
            vin: Number(document.getElementById('c-vin').value),
            r1_ohm: Number(document.getElementById('c-r1').value),
            r2_ohm: Number(document.getElementById('c-r2').value),
            r_load_ohm: numOrNull('c-rl'),
          };
        } else if (kind === 'rc_rl') {
          payload = {
            r_ohm: Number(document.getElementById('c-r').value),
            c_uf: numOrNull('c-c'),
            l_mh: numOrNull('c-l'),
          };
        } else if (kind === 'voltage_drop') {
          payload = {
            current_a: Number(document.getElementById('c-i').value),
            length_m: Number(document.getElementById('c-len').value),
            voltage_v: Number(document.getElementById('c-v').value),
            section_mm2: Number(document.getElementById('c-sec').value),
            material: document.getElementById('c-mat').value,
            three_phase: document.getElementById('c-3ph').value === 'true',
          };
        } else if (kind === 'convert') {
          payload = {
            kind: document.getElementById('c-kind').value,
            value: Number(document.getElementById('c-val').value),
          };
        }
        const res = await api(`/api/calc/${kind}`, 'POST', payload);
        document.getElementById('calc-output').textContent = res.summary + "\n" + JSON.stringify(res, null, 2);
        await refreshState();
      } catch (err) {
        showToast(err.message);
      }
    }

    function updateChecklist() {
      if (!appState) return;
      const key = document.getElementById('inp-profile').value;
      const prof = appState.profiles.find(p => p.key === key);
      if (!prof) return;
      document.getElementById('profile-pill').textContent = `${prof.name} · ${Math.round(prof.break_ratio*100)}% pausa`;
      document.getElementById('preflight-list').innerHTML = prof.preflight_checklist.map(i => `<li>${escapeHtml(i)}</li>`).join('');
      previewGuidance();
    }

    function previewGuidance() {
      const ch = Number(document.getElementById('inp-challenge').value || 3);
      const sk = Number(document.getElementById('inp-skill').value || 3);
      const cl = Number(document.getElementById('inp-clarity').value || 4);
      const box = document.getElementById('entry-guidance');
      if (cl <= 2) {
        box.textContent = "Clareza baixa: faça 10 min de levantamento de datasheets e premissas antes da imersão.";
      } else if (ch >= 3 && sk >= 3 && Math.abs(ch - sk) <= 1) {
        box.textContent = "Canal de Flow alinhado (Desafio ≈ Habilidade). Feche abas paralelas e inicie.";
      } else if (ch > sk) {
        box.textContent = "Desafio acima do domínio atual: quebre o problema em um sub-bloco testável de 15 min.";
      } else {
        box.textContent = "Atividade de baixa complexidade relativa: use desafio de velocidade ou automação.";
      }
    }

    async function startSession() {
      try {
        await api('/api/session/start', 'POST', {
          title: document.getElementById('inp-title').value,
          profile_key: document.getElementById('inp-profile').value,
          premises: document.getElementById('inp-premises').value,
          challenge: Number(document.getElementById('inp-challenge').value),
          skill: Number(document.getElementById('inp-skill').value),
          clarity: Number(document.getElementById('inp-clarity').value),
        });
        document.getElementById('interrupt-drawer').classList.add('hidden');
        document.getElementById('stop-drawer').classList.add('hidden');
        showToast('Imersão iniciada. Bom flow!');
        await refreshState();
      } catch (err) {
        showToast(err.message);
      }
    }

    async function stopSession() {
      try {
        const res = await api('/api/session/stop', 'POST', {
          where_stopped: document.getElementById('stop-where').value,
          next_step: document.getElementById('stop-next').value,
          blocker: document.getElementById('stop-blocker').value,
          flow_rating: Number(document.getElementById('stop-rating').value),
        });
        const brkMin = (res.session.recommended_break_seconds / 60).toFixed(1);
        showToast(`Sessão encerrada! Pausa sugerida: ${brkMin} min.`);
        document.getElementById('stop-where').value = '';
        document.getElementById('stop-next').value = '';
        document.getElementById('stop-blocker').value = '';
        document.getElementById('stop-drawer').classList.add('hidden');
        await refreshState();
      } catch (err) {
        showToast(err.message);
      }
    }

    async function addParking() {
      const inp = document.getElementById('inp-parking');
      if (!inp.value.trim()) return;
      try {
        await api('/api/parking', 'POST', {
          content: inp.value,
          category: document.getElementById('inp-parking-cat').value,
        });
        inp.value = '';
        await refreshState();
      } catch (err) {
        showToast(err.message);
      }
    }

    async function quickParkFromFocus() {
      const inp = document.getElementById('inp-note');
      if (!inp.value.trim()) return;
      try {
        await api('/api/parking', 'POST', { content: inp.value, category: 'pendencia' });
        inp.value = '';
        showToast('Capturado no Parking Lot sem sair do foco.');
        await refreshState();
      } catch (err) {
        showToast(err.message);
      }
    }

    async function toggleParking(id) {
      await api(`/api/parking/${id}/toggle`, 'POST', {});
      await refreshState();
    }

    async function addNote() {
      const inp = document.getElementById('inp-note');
      if (!inp.value.trim()) return;
      try {
        await api('/api/note', 'POST', { content: inp.value });
        inp.value = '';
        showToast('Nota salva no caderno da sessão.');
        await refreshState();
      } catch (err) {
        showToast(err.message);
      }
    }

    async function logInterruption(kind) {
      try {
        await api('/api/interruption', 'POST', { kind, note: '' });
        document.getElementById('interrupt-drawer').classList.add('hidden');
        showToast('Quebra de flow registrada na telemetria.');
        await refreshState();
      } catch (err) {
        showToast(err.message);
      }
    }

    function prefillFromSnapshot() {
      if (!appState || !appState.last_snapshot) return;
      const snap = appState.last_snapshot;
      if (snap.next_step) document.getElementById('inp-title').value = snap.next_step;
      if (snap.premises) document.getElementById('inp-premises').value = snap.premises;
      if (snap.profile_key) {
        document.getElementById('inp-profile').value = snap.profile_key;
        updateChecklist();
      }
      showToast('Contexto restaurado no formulário de início!');
    }

    async function exportSession(sessionId) {
      if (!sessionId) return;
      const res = await fetch(`/api/session/${sessionId}/export`);
      const text = await res.text();
      const blob = new Blob([text], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `voltflow-sessao-${sessionId}.md`;
      a.click();
      URL.revokeObjectURL(url);
    }

    function toggleAudio(kind) {
      const player = document.getElementById('noise-player');
      const btnBrown = document.getElementById('btn-brown');
      const btnPink = document.getElementById('btn-pink');
      if (currentAudioKind === kind && !player.paused) {
        player.pause();
        currentAudioKind = null;
        btnBrown.classList.remove('active-tab');
        btnPink.classList.remove('active-tab');
        return;
      }
      currentAudioKind = kind;
      player.src = `/api/audio/${kind}.wav`;
      player.play();
      btnBrown.classList.toggle('active-tab', kind === 'brown');
      btnPink.classList.toggle('active-tab', kind === 'pink');
    }

    function renderQuadrantSvg(points) {
      const size = 320;
      const pad = 34;
      const span = size - pad * 2;
      const toX = skill => pad + ((skill - 1) / 4) * span;
      const toY = ch => size - pad - ((ch - 1) / 4) * span;
      const colorMap = { flow: '#22c55e', anxiety: '#ef4444', boredom: '#f59e0b', apathy: '#64748b' };

      let dots = points.map(p => {
        const effSkill = (p.composed_skill !== undefined && p.composed_skill !== null) ? p.composed_skill : p.skill;
        const cx = toX(effSkill);
        const cy = toY(p.challenge);
        const col = colorMap[p.quadrant] || '#38bdf8';
        const r = p.has_camera_data && p.hybrid_flow_score !== null ? (5 + p.hybrid_flow_score / 28) : 6;
        const ring = p.has_camera_data ? `stroke="#38bdf8" stroke-width="2"` : `stroke="#0b1016" stroke-width="1.5"`;
        const camTip = p.has_camera_data
          ? ` | Composta c/ câmera: ${effSkill} | Híbrido: ${p.hybrid_flow_score}/100 | Presença: ${p.presence_pct}%`
          : '';
        return `<circle cx="${cx}" cy="${cy}" r="${r.toFixed(1)}" fill="${col}" fill-opacity="0.85" ${ring}>
          <title>${escapeHtml(p.title)} (D=${p.challenge}, H=${p.skill}, ${p.minutes} min${camTip})</title>
        </circle>`;
      }).join('');

      document.getElementById('quadrant-svg-wrap').innerHTML = `
        <svg viewBox="0 0 ${size} ${size}" width="100%" style="max-width:340px;background:#0b1016;border:1px solid #223042;border-radius:10px;">
          <rect x="${pad}" y="${pad}" width="${span}" height="${span}" fill="none" stroke="#223042"/>
          <polygon points="${toX(2.5)},${toY(2.5)} ${toX(5)},${toY(3.8)} ${toX(5)},${toY(5)} ${toX(3.8)},${toY(5)}" fill="rgba(34,197,94,0.12)" stroke="rgba(34,197,94,0.4)" stroke-dasharray="4 3"/>
          <text x="${pad+8}" y="${pad+16}" fill="#ef4444" font-size="11">ANSIEDADE</text>
          <text x="${size-pad-58}" y="${pad+16}" fill="#22c55e" font-size="11">FLOW</text>
          <text x="${pad+8}" y="${size-pad-8}" fill="#64748b" font-size="11">APATIA</text>
          <text x="${size-pad-52}" y="${size-pad-8}" fill="#f59e0b" font-size="11">TÉDIO</text>
          <text x="${size/2-62}" y="${size-8}" fill="#8ea3b8" font-size="10">Habilidade (composta c/ câmera) →</text>
          <text x="10" y="${size/2}" fill="#8ea3b8" font-size="11" transform="rotate(-90 12 ${size/2})">Desafio →</text>
          ${dots}
        </svg>
        <div class="muted" style="font-size:0.75rem; margin-top:4px;">Borda ciano = sessão composta com sinais da câmera</div>`;
    }

    function renderCameraTimelineSvg(timeline) {
      const wrap = document.getElementById('camera-chart-wrap');
      if (!timeline || timeline.length === 0) {
        wrap.innerHTML = `<div class="subpanel muted" style="font-size:0.8rem;">Ative a aba <strong>5. Câmera Flow</strong> para alimentar a curva de Atenção, Agitação e Fadiga neste gráfico.</div>`;
        return;
      }
      const w = 340;
      const h = 160;
      const padL = 30;
      const padR = 12;
      const padT = 22;
      const padB = 24;
      const innerW = w - padL - padR;
      const innerH = h - padT - padB;
      const n = timeline.length;
      const toX = idx => padL + (n === 1 ? innerW / 2 : (idx / (n - 1)) * innerW);
      const toY = pct => padT + innerH - (pct / 100) * innerH;

      const buildLine = key => timeline.map((pt, i) => `${toX(i).toFixed(1)},${toY(pt[key]).toFixed(1)}`).join(' ');
      const attPoints = buildLine('attention_pct');
      const fatPoints = buildLine('fatigue_pct');
      const motPoints = buildLine('motion_pct');

      const presenceDots = timeline.map((pt, i) => {
        const col = pt.face_detected ? '#22c55e' : '#ef4444';
        return `<circle cx="${toX(i).toFixed(1)}" cy="${toY(pt.attention_pct).toFixed(1)}" r="3" fill="${col}">
          <title>Atenção: ${pt.attention_pct}% | Fadiga: ${pt.fatigue_pct}% | Agitação: ${pt.motion_pct}% (${pt.state_label})</title>
        </circle>`;
      }).join('');

      wrap.innerHTML = `
        <svg viewBox="0 0 ${w} ${h}" width="100%" style="max-width:340px;background:#0b1016;border:1px solid #223042;border-radius:10px;">
          <line x1="${padL}" y1="${toY(50)}" x2="${w-padR}" y2="${toY(50)}" stroke="#223042" stroke-dasharray="3 3"/>
          <text x="6" y="${padT+6}" fill="#8ea3b8" font-size="9">100%</text>
          <text x="10" y="${toY(50)+3}" fill="#8ea3b8" font-size="9">50%</text>
          <text x="14" y="${h-padB}" fill="#8ea3b8" font-size="9">0%</text>
          <text x="${padL}" y="14" fill="#38bdf8" font-size="10" font-weight="bold">Sinais da Câmera (últimas ${n} amostras)</text>
          <polyline fill="none" stroke="#22c55e" stroke-width="2" points="${attPoints}" />
          <polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="${fatPoints}" />
          <polyline fill="none" stroke="#38bdf8" stroke-width="1.4" stroke-dasharray="3 2" points="${motPoints}" />
          ${presenceDots}
          <text x="${padL}" y="${h-6}" fill="#22c55e" font-size="9">● Atenção</text>
          <text x="${padL+64}" y="${h-6}" fill="#f59e0b" font-size="9">● Fadiga</text>
          <text x="${padL+122}" y="${h-6}" fill="#38bdf8" font-size="9">-- Agitação</text>
        </svg>`;
    }

    function escapeHtml(str) {
      return String(str || '').replace(/[&<>"']/g, c => ({
        '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
      }[c]));
    }

    function updateTimerReadouts() {
      if (!appState || !appState.active_session) return;
      const clock = fmtClock(liveElapsed);
      document.getElementById('timer-clock').textContent = clock;
      document.getElementById('header-status').textContent = `● ${clock} · EM IMERSÃO`;
      const prof = appState.profiles.find(p => p.key === appState.active_session.profile_key);
      const ratio = prof ? prof.break_ratio : 0.2;
      const brkMin = liveElapsed < 300 ? (liveElapsed > 0 ? 1.0 : 0.0) : Math.max(3, Math.min(25, (liveElapsed * ratio) / 60));
      document.getElementById('break-preview').textContent = `Pausa proporcional: ${brkMin.toFixed(1)} min`;

      const eyePill = document.getElementById('eye-pill');
      const thresholdSec = (prof ? prof.eye_rest_threshold_min : 45) * 60;
      if (liveElapsed >= thresholdSec) {
        eyePill.textContent = 'Descanso visual recomendado';
        eyePill.className = 'pill warn';
      } else {
        eyePill.textContent = 'Carga visual OK';
        eyePill.className = 'pill live';
      }
    }

    async function refreshState() {
      appState = await api('/api/state');

      const profSel = document.getElementById('inp-profile');
      if (profSel.options.length === 0) {
        profSel.innerHTML = appState.profiles.map(p => `<option value="${p.key}">${escapeHtml(p.name)}</option>`).join('');
        updateChecklist();
      }

      document.getElementById('interruption-buttons').innerHTML = Object.entries(appState.interruptions_catalog)
        .map(([k, lbl]) => `<button onclick="logInterruption('${k}')">${escapeHtml(lbl)}</button>`)
        .join('');

      const banner = document.getElementById('resume-banner');
      if (!appState.active_session && appState.last_snapshot) {
        const s = appState.last_snapshot;
        lastCompletedId = s.id;
        banner.classList.remove('hidden');
        document.getElementById('resume-text').innerHTML =
          `Última sessão: <strong>${escapeHtml(s.title)}</strong> | Onde parei: ${escapeHtml(s.where_stopped || '—')} | Próximo passo: <strong>${escapeHtml(s.next_step || '—')}</strong>`;
      } else {
        banner.classList.add('hidden');
      }

      const active = appState.active_session;
      document.getElementById('start-panel').classList.toggle('hidden', !!active);
      document.getElementById('active-panel').classList.toggle('hidden', !active);
      document.getElementById('notes-section').classList.toggle('hidden', !active);

      const headerStatus = document.getElementById('header-status');
      if (active) {
        headerStatus.className = 'pill live';
        const prof = appState.profiles.find(p => p.key === active.profile_key);
        document.getElementById('profile-pill').textContent = prof ? prof.name : active.profile_key;
        document.getElementById('active-title').textContent = active.title;
        document.getElementById('active-premises').textContent = active.premises ? `Premissas: ${active.premises}` : 'Sem premissas registradas';
        liveElapsed = appState.elapsed_seconds;
        updateTimerReadouts();
        if (!timerInterval) {
          timerInterval = setInterval(() => {
            liveElapsed += 1;
            updateTimerReadouts();
          }, 1000);
        }
        document.getElementById('notes-list').innerHTML = appState.bench_notes.length
          ? appState.bench_notes.map(n => `<div class="list-item"><span>${escapeHtml(n.content)}</span></div>`).join('')
          : '<div class="muted">Nenhuma anotação de bancada ainda.</div>';
      } else {
        headerStatus.textContent = 'Standby';
        headerStatus.className = 'pill';
        updateChecklist();
        if (timerInterval) { clearInterval(timerInterval); timerInterval = null; }
      }

      const pendingCount = appState.parking_items.filter(p => !p.resolved).length;
      document.getElementById('parking-count').textContent = `${pendingCount} pendentes`;
      document.getElementById('nav-park-badge').textContent = pendingCount;
      document.getElementById('parking-list').innerHTML = appState.parking_items.length
        ? appState.parking_items.map(p => `
            <div class="list-item ${p.resolved ? 'done' : ''}">
              <span><strong class="mono">[${escapeHtml(p.category)}]</strong> ${escapeHtml(p.content)}</span>
              <button onclick="toggleParking(${p.id})">${p.resolved ? 'Reabrir' : 'Concluir'}</button>
            </div>`).join('')
        : '<div class="muted">Parking Lot vazio — mente livre para imersão.</div>';

      document.getElementById('calc-history').innerHTML = appState.calculations.length
        ? appState.calculations.map(c => `<div class="list-item"><span class="mono">[${escapeHtml(c.tool_name)}] ${escapeHtml(c.summary)}</span></div>`).join('')
        : '<div class="muted">Nenhum cálculo registrado ainda.</div>';

      const t = appState.telemetry;
      document.getElementById('kpi-sessions').textContent = t.total_sessions;
      document.getElementById('kpi-minutes').textContent = t.total_focused_minutes;
      document.getElementById('kpi-flow-rate').textContent = `${t.flow_rate_pct}%`;
      document.getElementById('kpi-rating').textContent = t.avg_flow_rating ?? '—';
      const camSum = appState.camera_summary || {};
      const hybridVal = (t.avg_hybrid_flow_score !== null && t.avg_hybrid_flow_score !== undefined)
        ? t.avg_hybrid_flow_score
        : camSum.hybrid_flow_score;
      document.getElementById('kpi-hybrid').textContent =
        hybridVal !== null && hybridVal !== undefined
          ? `${hybridVal}/100`
          : '—';
      document.getElementById('peak-hour-pill').textContent = `Pico: ${t.peak_hour || '—'}`;
      renderQuadrantSvg(t.scatter_points || []);
      renderCameraTimelineSvg(t.camera_timeline || []);
      document.getElementById('telemetry-tips').innerHTML = (t.recommendations || [])
        .map(r => `<div class="list-item"><span>${escapeHtml(r)}</span></div>`).join('');

      document.getElementById('session-history').innerHTML = (appState.recent_sessions || [])
        .filter(s => s.status === 'completed')
        .slice(0, 8)
        .map(s => `
          <div class="list-item">
            <span><strong>${escapeHtml(s.title)}</strong> · ${Math.round(s.focused_seconds/60)} min · <span class="mono">${escapeHtml(s.quadrant)}</span></span>
            <button onclick="exportSession(${s.id})">.md</button>
          </div>`).join('') || '<div class="muted">Nenhuma sessão concluída.</div>';
    }

    async function startCameraSensor() {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        showToast('Navegador sem suporte a getUserMedia.');
        return;
      }
      try {
        camStream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 320 }, height: { ideal: 240 }, facingMode: 'user' },
          audio: false,
        });
        const video = document.getElementById('cam-video');
        video.srcObject = camStream;
        document.getElementById('btn-cam-start').classList.add('hidden');
        document.getElementById('btn-cam-stop').classList.remove('hidden');
        document.getElementById('nav-cam-badge').textContent = 'ON';
        document.getElementById('nav-cam-badge').className = 'pill live';
        camPrevFrame = null;
        camTickCount = 0;
        camLoopTimer = setInterval(processCameraFrame, 1000);
        showToast('Sensor de câmera local ativado.');
      } catch (err) {
        showToast('Permissão de câmera negada ou indisponível: ' + err.message);
      }
    }

    function stopCameraSensor() {
      if (camLoopTimer) {
        clearInterval(camLoopTimer);
        camLoopTimer = null;
      }
      if (camStream) {
        camStream.getTracks().forEach(t => t.stop());
        camStream = null;
      }
      const video = document.getElementById('cam-video');
      if (video) video.srcObject = null;
      camPrevFrame = null;
      document.getElementById('btn-cam-start').classList.remove('hidden');
      document.getElementById('btn-cam-stop').classList.add('hidden');
      document.getElementById('nav-cam-badge').textContent = 'OFF';
      document.getElementById('nav-cam-badge').className = 'pill';
      document.getElementById('cam-state').textContent = '—';
    }

    async function processCameraFrame() {
      const video = document.getElementById('cam-video');
      const canvas = document.getElementById('cam-canvas');
      if (!video || video.readyState < 2) return;
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      const w = canvas.width;
      const h = canvas.height;
      ctx.drawImage(video, 0, 0, w, h);
      const data = ctx.getImageData(0, 0, w, h).data;

      // Calcula movimento médio entre quadros e energia visual na região central
      let diffSum = 0;
      let centerContrastSum = 0;
      let centerCount = 0;
      const currLuma = new Float32Array(w * h);

      for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x++) {
          const idx = (y * w + x) * 4;
          const luma = 0.299 * data[idx] + 0.587 * data[idx + 1] + 0.114 * data[idx + 2];
          const p = y * w + x;
          currLuma[p] = luma;
          if (camPrevFrame) diffSum += Math.abs(luma - camPrevFrame[p]);
          if (x > w * 0.25 && x < w * 0.75 && y > h * 0.15 && y < h * 0.85) {
            if (x > 0) centerContrastSum += Math.abs(luma - currLuma[p - 1]);
            centerCount++;
          }
        }
      }

      const avgDiff = camPrevFrame ? diffSum / (w * h) : 0;
      camPrevFrame = currLuma;
      const motionScore = Math.min(1, avgDiff / 22);
      const textureScore = Math.min(1, (centerContrastSum / Math.max(1, centerCount)) / 14);

      let faceDetected = textureScore > 0.18;
      let attentionScore = faceDetected ? Math.max(0.2, 1 - motionScore * 0.7) : 0.0;

      if (camFaceDetector) {
        try {
          const faces = await camFaceDetector.detect(video);
          faceDetected = faces.length > 0;
          if (faceDetected) {
            const box = faces[0].boundingBox;
            const faceCx = box.x + box.width / 2;
            const offset = Math.abs(faceCx - video.videoWidth / 2) / Math.max(1, video.videoWidth / 2);
            attentionScore = Math.max(0, Math.min(1, 1 - offset * 1.1));
          } else {
            attentionScore = 0;
          }
        } catch (_e) {
          // Mantém heurística local se FaceDetector falhar
        }
      }

      const fatigueProxy = Math.min(1, (liveElapsed > 2400 ? 0.45 : 0.1) + (motionScore < 0.03 && faceDetected ? 0.25 : 0));
      let stateLabel = 'foco_estavel';
      if (!faceDetected) stateLabel = 'ausente';
      else if (fatigueProxy >= 0.65) stateLabel = 'fadiga_visual';
      else if (attentionScore < 0.65 || motionScore > 0.45) stateLabel = 'agitacao_distracao';

      document.getElementById('cam-state').textContent = stateLabel;
      document.getElementById('cam-presence').textContent = faceDetected ? 'Presente' : 'Ausente';
      document.getElementById('cam-attention').textContent = `${Math.round(attentionScore * 100)}%`;
      document.getElementById('cam-fatigue').textContent = `${Math.round(fatigueProxy * 100)}%`;

      camTickCount += 1;
      if (camTickCount % 5 === 0) {
        try {
          const res = await api('/api/camera/sample', 'POST', {
            face_detected: faceDetected,
            attention_score: Number(attentionScore.toFixed(3)),
            motion_score: Number(motionScore.toFixed(3)),
            fatigue_score: Number(fatigueProxy.toFixed(3)),
          });
          if (res.summary && res.summary.recommendation) {
            document.getElementById('cam-recommendation').textContent =
              `Amostras: ${res.summary.sample_count} | Índice Híbrido: ${res.summary.hybrid_flow_score}/100\n` +
              res.summary.recommendation;
          }
          await refreshState();
        } catch (_err) {
          // Silencioso em background
        }
      }
    }

    function openHud() {
      fetch('/api/hud/open', { method: 'POST' })
        .then((r) => r.json())
        .then((d) => showToast(d.opened ? 'Mini-HUD aberto.' : (d.error || 'Mini-HUD já está aberto.')))
        .catch(() => showToast('Não foi possível abrir o Mini-HUD.'));
    }

    // Atalho de 1 tecla: H abre o Mini-HUD (ignorado enquanto você digita em um campo).
    document.addEventListener('keydown', (e) => {
      const t = e.target;
      const typing = t && (['INPUT', 'TEXTAREA', 'SELECT'].includes(t.tagName) || t.isContentEditable);
      if (typing || e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.key === 'h' || e.key === 'H') { e.preventDefault(); openHud(); }
    });

    // Heartbeat: permite ao app standalone encerrar sozinho quando a janela é fechada.
    const pingServer = () => fetch('/api/ping').catch(() => {});
    pingServer();
    setInterval(pingServer, 5000);

    selectCalc('ohm');
    switchView('focus');
    refreshState();
  </script>
</body>
</html>
"""
