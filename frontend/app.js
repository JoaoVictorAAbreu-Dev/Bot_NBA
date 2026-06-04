const modeSelect = document.getElementById("mode");
const queryInput = document.getElementById("query");
const formRow = document.getElementById("form-row");
const runButton = document.getElementById("run");
const resetButton = document.getElementById("reset");
const output = document.getElementById("output");
const healthTitle = document.getElementById("health-title");
const healthDetails = document.getElementById("health-details");
const dotApp = document.getElementById("dot-app");
const pillDiscord = document.getElementById("pill-discord");
const pillBdl = document.getElementById("pill-bdl");
const pillSportsdb = document.getElementById("pill-sportsdb");

const samples = {
  time: "Lakers",
  player: "LeBron James",
  games: "2026-01-15",
};

function setPill(el, ok, textOn = "OK", textOff = "Ausente") {
  el.textContent = ok ? textOn : textOff;
  el.style.color = ok ? "#d1fae5" : "#fecaca";
  el.style.background = ok ? "rgba(74, 222, 128, 0.12)" : "rgba(251, 113, 133, 0.12)";
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderEmpty(message, sub = "") {
  output.innerHTML = `
    <div class="empty-state">
      <strong>${escapeHtml(message)}</strong>
      <p>${escapeHtml(sub)}</p>
    </div>
  `;
}

function renderEmbed({ title, description = "", fields = [] }) {
  const fieldsHtml = fields
    .map(
      (field) => `
        <div class="embed-field">
          <strong>${escapeHtml(field.name)}</strong>
          <span>${escapeHtml(field.value)}</span>
        </div>
      `,
    )
    .join("");

  output.innerHTML = `
    <div class="embed">
      <div class="embed-title">${escapeHtml(title)}</div>
      ${description ? `<div class="embed-description">${escapeHtml(description)}</div>` : ""}
      <div class="embed-grid">${fieldsHtml}</div>
    </div>
  `;
}

function setMode(mode) {
  const placeholders = {
    time: "Ex: Lakers",
    player: "Ex: LeBron James",
    games: "Ex: 2026-01-15",
    standings: "Sem parâmetro",
    quiz: "Sem parâmetro",
  };

  queryInput.disabled = mode === "standings" || mode === "quiz";
  queryInput.placeholder = placeholders[mode];
  queryInput.value = mode in samples ? samples[mode] : "";
}

async function loadHealth() {
  try {
    const response = await fetch("/api/health");
    const data = await response.json();

    setPill(pillDiscord, data.discord_configured);
    setPill(pillBdl, data.balldontlie_configured);
    setPill(pillSportsdb, data.thesportsdb_configured);

    const ready = data.discord_configured && data.balldontlie_configured;
    dotApp.style.background = ready ? "var(--success)" : "var(--warning)";
    healthTitle.textContent = ready ? "Ambiente pronto" : "Ambiente parcial";
    healthDetails.textContent = ready
      ? "Bot e dashboard têm as dependências principais configuradas."
      : "Alguma configuração ainda falta. O dashboard continua abrindo para diagnóstico.";
  } catch (error) {
    dotApp.style.background = "var(--danger)";
    healthTitle.textContent = "Falha ao consultar";
    healthDetails.textContent = "Não foi possível ler o estado local do dashboard.";
  }
}

async function runCommand() {
  const mode = modeSelect.value;
  renderEmpty("Consultando...", "Aguarde");

  try {
    let url = "";
    if (mode === "time") {
      url = `/api/time?nome=${encodeURIComponent(queryInput.value.trim())}`;
    } else if (mode === "player") {
      url = `/api/player?nome=${encodeURIComponent(queryInput.value.trim())}`;
    } else if (mode === "games") {
      url = `/api/games?data=${encodeURIComponent(queryInput.value.trim())}`;
    } else if (mode === "standings") {
      url = "/api/standings";
    } else if (mode === "quiz") {
      url = "/api/quiz";
    }

    const response = await fetch(url);
    const data = await response.json();

    if (!response.ok) {
      renderEmpty("Erro", data.detail || "Falha ao consultar a API local.");
      return;
    }

    if (mode === "time") {
      const team = data.team;
      renderEmbed({
        title: team.full_name,
        description: `Fonte: ${data.source}`,
        fields: [
          { name: "Cidade", value: team.city || "N/A" },
          { name: "Conferência", value: team.conference || "N/A" },
          { name: "Divisão", value: team.division || "N/A" },
          { name: "Abreviação", value: team.abbreviation || "N/A" },
        ],
      });
      return;
    }

    if (mode === "player") {
      const player = data.player;
      const team = data.team;
      renderEmbed({
        title: `${player.first_name || ""} ${player.last_name || ""}`.trim(),
        description: `Fonte: ${data.source}`,
        fields: [
          { name: "Posição", value: player.position || "N/A" },
          { name: "Altura", value: player.height || "N/A" },
          { name: "Peso", value: player.weight ? `${player.weight} lbs` : "N/A" },
          { name: "Time atual", value: team ? team.full_name : "N/A" },
          { name: "Universidade", value: player.college || "N/A" },
          { name: "País", value: player.country || "N/A" },
        ],
      });
      return;
    }

    if (mode === "games") {
      const fields = data.games.length
        ? data.games.map((game) => {
            if (game.home_team) {
              const home = game.home_team;
              const away = game.visitor_team;
              return {
                name: `${away.full_name} vs ${home.full_name}`,
                value: `${away.abbreviation} ${game.visitor_team_score} x ${game.home_team_score} ${home.abbreviation}\nStatus: ${game.status}`,
              };
            }
            return {
              name: `${game.strAwayTeam} vs ${game.strHomeTeam}`,
              value: `${game.strAwayTeam} ${game.intAwayScore} x ${game.intHomeScore} ${game.strHomeTeam}\nStatus: ${game.strStatus || game.strProgress || "N/A"}`,
            };
          })
        : [{ name: "Sem partidas", value: "Nenhum jogo encontrado nesta data." }];

      renderEmbed({
        title: `Jogos de ${data.date}`,
        description: `Fonte: ${data.source}`,
        fields,
      });
      return;
    }

    if (mode === "standings") {
      const fields = [
        {
          name: "Temporada",
          value: String(data.season),
        },
        ...data.standings.slice(0, 8).map((item) => ({
          name: item.team.full_name,
          value: `#${item.conference_rank} | ${item.wins}-${item.losses} | ${item.team.conference}`,
        })),
      ];
      renderEmbed({
        title: "Classificação NBA",
        description: "Leste e Oeste",
        fields,
      });
      return;
    }

    if (mode === "quiz") {
      renderEmbed({
        title: "Quiz NBA",
        description: data.question,
        fields: data.options.map((option, index) => ({
          name: `Alternativa ${index + 1}`,
          value: option,
        })),
      });
    }
  } catch (error) {
    renderEmpty("Falha de rede", "O dashboard local não respondeu.");
  }
}

modeSelect.addEventListener("change", () => setMode(modeSelect.value));
runButton.addEventListener("click", runCommand);
resetButton.addEventListener("click", () => renderEmpty("Pronto para consulta", "Escolha um comando e execute para ver a resposta."));

document.querySelectorAll("[data-sample]").forEach((button) => {
  button.addEventListener("click", () => {
    const sample = button.dataset.sample;
    modeSelect.value = sample;
    setMode(sample);
    runCommand();
  });
});

setMode(modeSelect.value);
loadHealth();
