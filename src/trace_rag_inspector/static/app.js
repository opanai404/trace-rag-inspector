const queryForm = document.querySelector("#queryForm");
const queryInput = document.querySelector("#queryInput");
const topKInput = document.querySelector("#topK");
const answerText = document.querySelector("#answerText");
const evidenceList = document.querySelector("#evidenceList");
const resultCount = document.querySelector("#resultCount");
const graphSvg = document.querySelector("#graphSvg");
const graphCount = document.querySelector("#graphCount");
const timelineList = document.querySelector("#timelineList");
const timelineCount = document.querySelector("#timelineCount");
const healthStatus = document.querySelector("#healthStatus");

async function loadHealth() {
  try {
    const response = await fetch("/api/health");
    const payload = await response.json();
    healthStatus.textContent = `${payload.documents} docs / ${payload.chunks} chunks`;
    healthStatus.dataset.state = "ok";
  } catch (error) {
    healthStatus.textContent = "API unavailable";
    healthStatus.dataset.state = "error";
  }
}

async function runQuery(query, topK) {
  setBusy(true);
  try {
    const response = await fetch("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, top_k: Number(topK) })
    });
    if (!response.ok) {
      throw new Error(`Query failed with HTTP ${response.status}`);
    }
    renderResults(await response.json());
  } catch (error) {
    answerText.textContent = error.message;
    evidenceList.replaceChildren();
    renderGraph({ nodes: [], edges: [] });
    renderTimeline([]);
  } finally {
    setBusy(false);
  }
}

function setBusy(isBusy) {
  queryForm.querySelector("button").disabled = isBusy;
  queryForm.setAttribute("aria-busy", String(isBusy));
}

function renderResults(payload) {
  answerText.textContent = payload.answer;
  renderEvidence(payload.retrieval, payload.citations);
  renderGraph(payload.graph);
  renderTimeline(payload.timeline);
}

function renderEvidence(retrieval, citations) {
  resultCount.textContent = `${retrieval.length} chunk${retrieval.length === 1 ? "" : "s"}`;
  const citationByChunk = new Map(citations.map((citation) => [citation.chunk_id, citation]));
  const nodes = retrieval.map((hit) => {
    const citation = citationByChunk.get(hit.chunk.chunk_id);
    const item = document.createElement("article");
    item.className = "evidence-item";

    const matchedTerms = hit.matched_terms.length
      ? hit.matched_terms.map((term) => `<span>${escapeHtml(term)}</span>`).join("")
      : "<span>heading/title</span>";

    item.innerHTML = `
      <div class="evidence-top">
        <div>
          <div class="evidence-title">${escapeHtml(hit.rank + ". " + hit.chunk.heading)}</div>
          <div class="evidence-meta">${escapeHtml(hit.chunk.document_title)} lines ${escapeHtml(citation?.line_range ?? "")}</div>
        </div>
        <div class="score-chip">${hit.score.toFixed(4)}</div>
      </div>
      <p class="excerpt">${escapeHtml(citation?.excerpt ?? hit.chunk.text.slice(0, 180))}</p>
      <div class="terms">${matchedTerms}</div>
      <div class="lineage">${escapeHtml(hit.chunk.source_path)}</div>
    `;
    return item;
  });
  evidenceList.replaceChildren(...nodes);
}

function renderGraph(graph) {
  graphCount.textContent = `${graph.edges.length} link${graph.edges.length === 1 ? "" : "s"}`;
  graphSvg.replaceChildren();

  if (!graph.nodes.length) {
    return;
  }

  const queryNode = graph.nodes.find((node) => node.type === "query");
  const chunkNodes = graph.nodes.filter((node) => node.type === "chunk");
  const documentNodes = graph.nodes.filter((node) => node.type === "document");
  const positions = new Map();

  if (queryNode) {
    positions.set(queryNode.id, { x: 70, y: 150 });
  }
  chunkNodes.forEach((node, index) => {
    const y = 70 + index * Math.max(36, 170 / Math.max(chunkNodes.length - 1, 1));
    positions.set(node.id, { x: 220, y });
  });
  documentNodes.forEach((node, index) => {
    const y = 85 + index * Math.max(54, 140 / Math.max(documentNodes.length - 1, 1));
    positions.set(node.id, { x: 350, y });
  });

  graph.edges.forEach((edge) => {
    const start = positions.get(edge.source);
    const end = positions.get(edge.target);
    if (!start || !end) return;
    const line = svg("line", {
      x1: start.x,
      y1: start.y,
      x2: end.x,
      y2: end.y,
      class: "graph-edge"
    });
    graphSvg.append(line);
  });

  graph.nodes.forEach((node) => {
    const point = positions.get(node.id);
    if (!point) return;
    const group = svg("g", {});
    group.append(svg("circle", {
      cx: point.x,
      cy: point.y,
      r: node.type === "query" ? 14 : 10,
      class: `graph-node ${node.type}`
    }));
    const label = svg("text", {
      x: point.x,
      y: point.y + 26,
      "text-anchor": "middle",
      class: "graph-label"
    });
    label.textContent = trimLabel(node.label);
    group.append(label);
    graphSvg.append(group);
  });
}

function renderTimeline(events) {
  timelineCount.textContent = `${events.length} event${events.length === 1 ? "" : "s"}`;
  const nodes = events.map((event) => {
    const item = document.createElement("li");
    item.innerHTML = `
      <div class="timeline-label">${event.step}. ${escapeHtml(event.label)} <span class="evidence-meta">+${event.relative_time_ms}ms</span></div>
      <div class="timeline-detail">${escapeHtml(event.detail)}</div>
    `;
    return item;
  });
  timelineList.replaceChildren(...nodes);
}

function svg(name, attributes) {
  const element = document.createElementNS("http://www.w3.org/2000/svg", name);
  Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
  return element;
}

function trimLabel(value) {
  return value.length > 24 ? `${value.slice(0, 21)}...` : value;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

queryForm.addEventListener("submit", (event) => {
  event.preventDefault();
  runQuery(queryInput.value, topKInput.value);
});

document.querySelectorAll("[data-query]").forEach((button) => {
  button.addEventListener("click", () => {
    queryInput.value = button.dataset.query;
    runQuery(queryInput.value, topKInput.value);
  });
});

await loadHealth();
await runQuery(queryInput.value, topKInput.value);
