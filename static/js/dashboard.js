/* ==============================================================================
   NOLIMIT TOPIC INTELLIGENCE - MODERN EXECUTIVE DASHBOARD CONTROLLER (JAVASCRIPT)
   Design Reference: Minimalist SaaS White, Instant Client-Side CSV Parsing, ApexCharts
   ============================================================================== */

let currentData = null;
let charts = {};

function bootDashboard() {
  console.log("🚀 Booting NoLimit Topic Intelligence Dashboard...");
  initUIEvents();
  initSampleIfAvailable();
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", bootDashboard);
} else {
  bootDashboard();
}

function initUIEvents() {
  // 1. Segmented Control for Topic Count
  const segBtns = document.querySelectorAll(".seg-btn");
  const numTopicsInput = document.getElementById("numTopicsInput");
  segBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      segBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const kVal = btn.getAttribute("data-topics");
      if (numTopicsInput) numTopicsInput.value = kVal;
    });
  });

  // 2. Client-Side Instant CSV Header Parser
  const fileInput = document.getElementById("csvFileInput");
  const fileNameDisplay = document.getElementById("fileNameDisplay");
  if (fileInput) {
    fileInput.addEventListener("change", (e) => {
      if (e.target.files && e.target.files.length > 0) {
        const file = e.target.files[0];
        if (fileNameDisplay) fileNameDisplay.textContent = file.name;
        
        // Auto-detect brand name from filename
        const fNameLower = file.name.toLowerCase();
        const brandInput = document.getElementById("brandInput");
        if (brandInput) {
          if (fNameLower.includes("alfamart")) brandInput.value = "Alfamart";
          else if (fNameLower.includes("indomaret")) brandInput.value = "Indomaret";
          else if (fNameLower.includes("harita")) brandInput.value = "Harita Nickel";
        }
        
        parseCSVHeaderClientSide(file);
      }
    });
  }

  // 3. Demo Button
  const btnDemo = document.getElementById("btnLoadDemo");
  if (btnDemo) {
    btnDemo.addEventListener("click", () => {
      if (fileNameDisplay) fileNameDisplay.textContent = "Harita_Nickel_Sample.csv (Data Demo)";
      const brandInput = document.getElementById("brandInput");
      if (brandInput) brandInput.value = "Harita Nickel";
      loadDemoColumns();
      runAnalysis(true);
    });
  }

  // 4. Run Analysis Button
  const btnRun = document.getElementById("btnRunAnalysis");
  if (btnRun) {
    btnRun.addEventListener("click", () => {
      const isDemo = fileNameDisplay && fileNameDisplay.textContent.includes("Harita_Nickel_Sample");
      runAnalysis(isDemo);
    });
  }

  // 5. Sidebar Navigation (Switching Tab Panes)
  const menuItems = document.querySelectorAll(".menu-item");
  menuItems.forEach(item => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      menuItems.forEach(m => m.classList.remove("active"));
      document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));

      item.classList.add("active");
      const targetId = item.getAttribute("data-tab");
      const targetPane = document.getElementById(targetId);
      if (targetPane) {
        targetPane.classList.add("active");
      }
      window.dispatchEvent(new Event('resize'));
    });
  });

  // 6. Search Filter in Data Table
  const searchInput = document.getElementById("tableSearchInput");
  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      filterTable(e.target.value);
    });
  }
}

// --- INSTANT CLIENT-SIDE CSV HEADER EXTRACTION ---
function parseCSVHeaderClientSide(file) {
  const badge = document.getElementById("detectedColsBadge");
  if (badge) badge.textContent = "Membaca kolom file...";

  const reader = new FileReader();
  reader.onload = function(e) {
    try {
      const text = e.target.result;
      const firstLine = text.split(/\r\n|\n|\r/)[0];
      const headers = extractCSVLine(firstLine);

      if (headers && headers.length > 0) {
        populateDropdowns(headers);
        if (badge) {
          badge.textContent = `✓ ${headers.length} Kolom Terdeteksi`;
          badge.style.color = "#065F46";
          badge.style.background = "#ECFDF5";
          badge.style.borderColor = "#A7F3D0";
        }
      } else {
        fallbackServerColumnCheck(file);
      }
    } catch (err) {
      console.error("CSV parse error:", err);
      fallbackServerColumnCheck(file);
    }
  };
  reader.onerror = function() {
    fallbackServerColumnCheck(file);
  };
  reader.readAsText(file.slice(0, 30000));
}

function extractCSVLine(line) {
  let delimiter = ',';
  if ((line.match(/;/g) || []).length > (line.match(/,/g) || []).length) delimiter = ';';
  else if ((line.match(/\t/g) || []).length > (line.match(/,/g) || []).length) delimiter = '\t';

  const result = [];
  let cur = '';
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"' || ch === "'") {
      inQuotes = !inQuotes;
    } else if (ch === delimiter && !inQuotes) {
      result.push(cur.trim().replace(/^["']|["']$/g, ''));
      cur = '';
    } else {
      cur += ch;
    }
  }
  if (cur.trim()) result.push(cur.trim().replace(/^["']|["']$/g, ''));
  return result.map(h => h.replace(/^\ufeff/, '')).filter(h => h.length > 0);
}

function populateDropdowns(columns, preferredText = "", preferredSent = "") {
  const selectText = document.getElementById("selectTextCol");
  const selectSent = document.getElementById("selectSentCol");
  if (!selectText || !selectSent) return;

  selectText.innerHTML = "";
  selectSent.innerHTML = "";

  // Identify Best Default Text Column
  let defaultText = preferredText;
  if (!defaultText || !columns.includes(defaultText)) {
    const textCandidates = ['content', 'Full Text', 'text', 'komentar', 'tweet', 'Content', 'Text', 'isi'];
    for (const c of textCandidates) {
      if (columns.includes(c)) { defaultText = c; break; }
    }
    if (!defaultText) defaultText = columns[0];
  }

  // Identify Best Default Sentiment Column
  let defaultSent = preferredSent;
  if (!defaultSent || !columns.includes(defaultSent)) {
    const sentCandidates = ['final_sentiment', 'Sentiment', 'sentiment', 'sentimen', 'label', 'Label'];
    for (const c of sentCandidates) {
      if (columns.includes(c)) { defaultSent = c; break; }
    }
    if (!defaultSent) defaultSent = columns.length > 1 ? columns[1] : columns[0];
  }

  columns.forEach(col => {
    const opt1 = document.createElement("option");
    opt1.value = col;
    opt1.textContent = col;
    if (col === defaultText) opt1.selected = true;
    selectText.appendChild(opt1);

    const opt2 = document.createElement("option");
    opt2.value = col;
    opt2.textContent = col;
    if (col === defaultSent) opt2.selected = true;
    selectSent.appendChild(opt2);
  });
  console.log("Populated dropdowns with", columns.length, "cols. Default:", defaultText, defaultSent);
}

function loadDemoColumns() {
  const sampleColumns = [
    'date_created', 'from_username', 'name', 'content', 'final_sentiment', 
    'retweet_from_username', 'like', 'comment', 'engagement', 'location', 'label'
  ];
  populateDropdowns(sampleColumns, 'content', 'final_sentiment');
  const badge = document.getElementById("detectedColsBadge");
  if (badge) {
    badge.textContent = "✓ Data Demo Harita Terpilih";
    badge.style.color = "#065F46";
    badge.style.background = "#ECFDF5";
    badge.style.borderColor = "#A7F3D0";
  }
}

async function fallbackServerColumnCheck(file) {
  const formData = new FormData();
  formData.append("file", file);
  try {
    const r = await fetch("/api/preview-columns", { method: "POST", body: formData });
    const data = await r.json();
    if (data.status === "success" && data.columns) {
      populateDropdowns(data.columns, data.suggested_text, data.suggested_sent);
      const badge = document.getElementById("detectedColsBadge");
      if (badge) {
        badge.textContent = `✓ ${data.columns.length} Kolom Terdeteksi (Server)`;
        badge.style.color = "#065F46";
        badge.style.background = "#ECFDF5";
        badge.style.borderColor = "#A7F3D0";
      }
    }
  } catch (e) {
    console.error("Column check error:", e);
  }
}

function initSampleIfAvailable() {
  loadDemoColumns();
}

// --- MAIN RUN ANALYSIS PIPELINE ---
async function runAnalysis(useSample = false) {
  const fileInput = document.getElementById("csvFileInput");
  const brandInput = document.getElementById("brandInput").value.trim() || "Harita Nickel";
  const numTopics = document.getElementById("numTopicsInput").value || 4;
  const apiKey = document.getElementById("apiKeyInput").value.trim();
  const selectText = document.getElementById("selectTextCol");
  const selectSent = document.getElementById("selectSentCol");

  const hasFile = fileInput && fileInput.files && fileInput.files.length > 0;
  if (!useSample && !hasFile) {
    alert("Silakan pilih file CSV terlebih dahulu atau klik tombol 'Muat Data Demo'!");
    return;
  }

  // Show Progress Card
  const progressCard = document.getElementById("progressCard");
  const emptyState = document.getElementById("emptyState");
  const dashboardResults = document.getElementById("dashboardResults");

  if (progressCard) progressCard.style.display = "block";
  if (emptyState) emptyState.style.display = "none";
  if (dashboardResults) dashboardResults.style.display = "none";

  // Build FormData
  const formData = new FormData();
  formData.append("brand", brandInput);
  formData.append("num_topics", numTopics);
  formData.append("api_key", apiKey);

  if (selectText && selectText.value) {
    formData.append("text_col", selectText.value);
  }
  if (selectSent && selectSent.value) {
    formData.append("sent_col", selectSent.value);
  }

  if (useSample) {
    formData.append("use_sample", "true");
  } else {
    formData.append("file", fileInput.files[0]);
  }

  updateProgress(25, "step1", "Membersihkan teks warganet (menjaga kata slang & dialek)...");

  try {
    setTimeout(() => { updateProgress(50, "step2", "Mengekstrak fitur n-gram TF-IDF unigram & bigram..."); }, 700);
    setTimeout(() => { updateProgress(75, "step3", "Menjalankan dekomposisi matriks NMF (V ≈ W × H)..."); }, 1600);
    setTimeout(() => { updateProgress(90, "step4", "Menghubungkan ke Gemini Flash untuk Audit POV Bisnis..."); }, 2600);

    const response = await fetch("/api/analyze", {
      method: "POST",
      body: formData
    });

    const result = await response.json();

    if (result.status === "success") {
      updateProgress(100, "step4", "Analisis Selesai! Menyiapkan visualisasi dashboard...");
      setTimeout(() => {
        if (progressCard) progressCard.style.display = "none";
        renderDashboard(result);
      }, 500);
    } else {
      alert("Gagal melakukan analisis: " + (result.message || "Unknown error"));
      if (progressCard) progressCard.style.display = "none";
      if (emptyState) emptyState.style.display = "block";
    }
  } catch (err) {
    console.error("Analysis execution error:", err);
    alert("Terjadi kesalahan koneksi server: " + err.message);
    if (progressCard) progressCard.style.display = "none";
    if (emptyState) emptyState.style.display = "block";
  }
}

function updateProgress(percent, stepId, text) {
  const fill = document.getElementById("progressFill");
  const statusText = document.getElementById("progressStatusText");
  if (fill) fill.style.width = percent + "%";
  if (statusText) statusText.textContent = text;

  const steps = ["step1", "step2", "step3", "step4"];
  const curIdx = steps.indexOf(stepId);
  steps.forEach((s, idx) => {
    const el = document.getElementById(s);
    if (el) {
      if (idx <= curIdx) el.classList.add("active");
      else el.classList.remove("active");
    }
  });
}

// --- RENDER COMPLETE EXECUTIVE DASHBOARD ---
function renderDashboard(data) {
  currentData = data;
  const dashboardResults = document.getElementById("dashboardResults");
  if (dashboardResults) dashboardResults.style.display = "block";

  // 1. KPI Summary Cards
  renderKPICards(data.summary);

  // 2. Main ApexCharts Stacked Bar Chart
  renderMainStackedChart(data);

  // 3. Summary Topic Tiles
  renderTopicSummaryTiles(data.topics);

  // 4. Tab 2: POV Business Audit Cards (Render both on Overview and tabTopics!)
  renderTopicsPOVStack(data.topics, "overviewTopicsContainer");
  renderTopicsPOVStack(data.topics, "topicsListContainer");

  // 5. Tab 3: Dapur Algoritma Details
  renderDapurAlgoritma(data.summary, data.top_tfidf);

  // 6. Tab 4: Data Table Explorer
  renderTable(data.posts_sample);

  // Download Button Link
  const btnDl = document.getElementById("btnDownloadCSV");
  if (btnDl) btnDl.href = data.summary.download_url;

  // Scroll smoothly down to dashboard results
  dashboardResults.scrollIntoView({ behavior: 'smooth' });
}

// 1. TOP KPI SUMMARY CARDS (REFERENCE STYLE)
function renderKPICards(sum) {
  const tot = sum.total_rows || 1;
  const unq = sum.unique_rows || 0;
  const dup = sum.duplicate_count !== undefined ? sum.duplicate_count : Math.max(0, tot - unq);

  document.getElementById("statTotalPosts").textContent = tot.toLocaleString();
  document.getElementById("statUniquePosts").textContent = unq.toLocaleString();
  document.getElementById("statDuplicatePosts").textContent = dup.toLocaleString();

  // Extract sentiments safely case-insensitively
  const sentCounts = sum.sentiment_counts || sum.sentiment_overview || {};
  let pos = 0, neu = 0, neg = 0;
  for (const [k, v] of Object.entries(sentCounts)) {
    const kLow = k.toLowerCase();
    const val = Number(v) || 0;
    if (kLow.startsWith("pos")) pos += val;
    else if (kLow.startsWith("neg")) neg += val;
    else neu += val;
  }

  const pPos = (pos / tot) * 100;
  const pNeu = (neu / tot) * 100;
  const pNeg = (neg / tot) * 100;

  const barPos = document.getElementById("barPos");
  const barNeu = document.getElementById("barNeu");
  const barNeg = document.getElementById("barNeg");
  if (barPos) barPos.style.width = `${Math.max(pPos, 5)}%`;
  if (barNeu) barNeu.style.width = `${Math.max(pNeu, 5)}%`;
  if (barNeg) barNeg.style.width = `${Math.max(pNeg, 5)}%`;

  // NLP Metric Card
  const silVal = typeof sum.silhouette_score === 'number' ? sum.silhouette_score.toFixed(3) : '0.00';
  document.getElementById("statSilhouette").textContent = silVal;
  document.getElementById("statReconErr").textContent = sum.reconstruction_error !== undefined ? sum.reconstruction_error : '0.00';

  // Coherence Confidence percentage
  const silNum = typeof sum.silhouette_score === 'number' ? sum.silhouette_score : 0;
  const conf = Math.min(98, Math.max(75, Math.round(silNum * 40 + 82)));
  document.getElementById("statCoherenceVal").textContent = `${conf}%`;
}

// --- HELPER: SENTIMENT BREAKDOWN & FLOATING HOVER POPOVER ---
function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function getSentimentBreakdown(topic) {
  const b = (topic && topic.sent_breakdown) || {};
  let pos = 0, neu = 0, neg = 0;
  for (const [k, v] of Object.entries(b)) {
    const kl = k.toLowerCase();
    const val = Number(v) || 0;
    if (kl.startsWith("pos")) pos += val;
    else if (kl.startsWith("neg")) neg += val;
    else neu += val;
  }
  return { pos, neu, neg };
}

function getOrCreateTopicPopover() {
  let pop = document.getElementById("topicHoverPopover");
  if (!pop) {
    pop = document.createElement("div");
    pop.id = "topicHoverPopover";
    pop.className = "topic-popover";
    document.body.appendChild(pop);
  }
  return pop;
}

function showTopicPopover(anchorEl, topic, accentColor = "#3B82F6") {
  if (!anchorEl || !topic) return;
  const pop = getOrCreateTopicPopover();
  const { pos, neu, neg } = getSentimentBreakdown(topic);
  const fullTitle = escapeHtml(cleanDisplayText(topic.judul) || `Topik #${topic.rank}`);
  const snippet = escapeHtml(cleanDisplayText(topic.konteks || topic.ringkasan_konteks || topic.audit_pov) || "");
  const rawKws = (topic.keywords || topic.top_words || []).slice(0, 5);
  const kwChips = rawKws.map(w => `<span class="pop-kw-chip">${escapeHtml(w.term || w.word || w)}</span>`).join("");

  pop.innerHTML = `
    <div class="pop-header">
      <span class="pop-rank-badge" style="color:${accentColor}; background:${accentColor}15;">
        <span style="width:7px;height:7px;border-radius:50%;background:${accentColor};display:inline-block;"></span>
        Topik #${topic.rank}
      </span>
      <span class="pop-count-badge">${topic.count} Percakapan (${topic.percentage}%)</span>
    </div>
    <div class="pop-title">${fullTitle}</div>
    <div class="pop-sent-row">
      <span class="pop-sent-chip"><span style="width:7px;height:7px;border-radius:50%;background:#3B82F6;"></span> Positif: ${pos}</span>
      <span class="pop-sent-chip"><span style="width:7px;height:7px;border-radius:50%;background:#94A3B8;"></span> Netral: ${neu}</span>
      <span class="pop-sent-chip"><span style="width:7px;height:7px;border-radius:50%;background:#F59E0B;"></span> Negatif: ${neg}</span>
    </div>
    ${kwChips ? `<div class="pop-kw-row">${kwChips}</div>` : ""}
    ${snippet ? `<div class="pop-snippet">${snippet}</div>` : ""}
    <div class="pop-footer-hint">
      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"/></svg>
      Klik untuk menuju detail topik &amp; rekomendasi aksi
    </div>
  `;

  pop.style.display = "block";
  const rect = anchorEl.getBoundingClientRect();
  const popRect = pop.getBoundingClientRect();

  let top = rect.bottom + 10;
  if (top + popRect.height > window.innerHeight - 12) {
    top = Math.max(12, rect.top - popRect.height - 10);
  }
  let left = rect.left;
  if (left + popRect.width > window.innerWidth - 12) {
    left = Math.max(12, window.innerWidth - popRect.width - 12);
  }

  pop.style.top = `${top}px`;
  pop.style.left = `${left}px`;
  requestAnimationFrame(() => pop.classList.add("visible"));
}

function hideTopicPopover() {
  const pop = document.getElementById("topicHoverPopover");
  if (!pop) return;
  pop.classList.remove("visible");
  pop.style.display = "none";
}

function scrollToTopicCard(rank) {
  hideTopicPopover();
  const target = document.getElementById(`overview-topic-card-${rank}`);
  if (!target) return;
  target.scrollIntoView({ behavior: "smooth", block: "center" });
  target.classList.add("topic-card-highlight");
  setTimeout(() => target.classList.remove("topic-card-highlight"), 1600);
}

// 2. MAIN STACKED BAR CHART (REFERENCE STYLE)
function renderMainStackedChart(data) {
  const chartEl = document.querySelector("#chartMainStacked");
  if (!chartEl) return;

  if (typeof ApexCharts === 'undefined') {
    console.warn("ApexCharts not ready, retrying in 150ms...");
    setTimeout(() => renderMainStackedChart(data), 150);
    return;
  }

  if (charts.mainStacked) {
    try { charts.mainStacked.destroy(); } catch(e){}
  }

  const posCounts = [];
  const neuCounts = [];
  const negCounts = [];

  data.topics.forEach(t => {
    const { pos, neu, neg } = getSentimentBreakdown(t);
    posCounts.push(pos);
    neuCounts.push(neu);
    negCounts.push(neg);
  });

  const options = {
    series: [
      { name: 'Positif', data: posCounts },
      { name: 'Netral', data: neuCounts },
      { name: 'Negatif', data: negCounts }
    ],
    chart: {
      type: 'bar',
      height: 330,
      stacked: true,
      fontFamily: 'Plus Jakarta Sans, sans-serif',
      toolbar: { show: false },
      events: {
        dataPointSelection: function(event, chartContext, config) {
          const t = data.topics[config.dataPointIndex];
          if (t) scrollToTopicCard(t.rank);
        }
      }
    },
    colors: ['#3B82F6', '#94A3B8', '#F59E0B'],
    plotOptions: {
      bar: {
        horizontal: false,
        borderRadius: 4,
        columnWidth: '38%'
      }
    },
    dataLabels: { enabled: false },
    xaxis: {
      categories: data.topics.map(t => {
        const j = cleanDisplayText(t.judul) || `Topik ${t.rank}`;
        return `Topik #${t.rank}: ${j.length > 25 ? j.slice(0, 25) + '...' : j}`;
      }),
      labels: { style: { fontSize: '11px', fontWeight: 600 } }
    },
    yaxis: {
      title: { text: 'Volume Komentar', style: { fontSize: '11px', color: '#64748B' } }
    },
    tooltip: {
      shared: true,
      intersect: false,
      custom: function({ dataPointIndex }) {
        const t = data.topics[dataPointIndex];
        if (!t) return "";
        const { pos, neu, neg } = getSentimentBreakdown(t);
        const fullTitle = escapeHtml(cleanDisplayText(t.judul) || `Topik #${t.rank}`);
        const snippet = escapeHtml(cleanDisplayText(t.konteks || t.ringkasan_konteks || t.audit_pov) || "");
        return `
          <div class="custom-apex-tooltip">
            <div class="pop-header" style="margin-bottom:6px;">
              <span class="pop-rank-badge">Topik #${t.rank}</span>
              <span class="pop-count-badge">${t.count} Percakapan (${t.percentage}%)</span>
            </div>
            <div class="pop-title" style="font-size:0.88rem; margin-bottom:8px;">${fullTitle}</div>
            <div class="pop-sent-row" style="margin-bottom:${snippet ? '8px' : '0'};">
              <span class="pop-sent-chip"><span style="width:7px;height:7px;border-radius:50%;background:#3B82F6;"></span> Positif: ${pos}</span>
              <span class="pop-sent-chip"><span style="width:7px;height:7px;border-radius:50%;background:#94A3B8;"></span> Netral: ${neu}</span>
              <span class="pop-sent-chip"><span style="width:7px;height:7px;border-radius:50%;background:#F59E0B;"></span> Negatif: ${neg}</span>
            </div>
            ${snippet ? `<div class="pop-snippet" style="margin-bottom:0; font-size:0.74rem;">${snippet}</div>` : ""}
          </div>
        `;
      }
    },
    legend: { position: 'top', horizontalAlign: 'left', fontSize: '12px' },
    fill: { opacity: 1 }
  };

  chartEl.innerHTML = "";
  charts.mainStacked = new ApexCharts(chartEl, options);
  charts.mainStacked.render();

  // Render Legend Row with Hover Popover & Click-to-Scroll
  const legendRow = document.getElementById("chartLegendRow");
  if (legendRow) {
    legendRow.innerHTML = "";
    const colors = ['#3B82F6', '#10B981', '#8B5CF6', '#F59E0B', '#EC4899', '#06B6D4'];

    data.topics.forEach((t, i) => {
      const col = colors[i % colors.length];
      const div = document.createElement("div");
      div.className = "legend-item";
      div.innerHTML = `
        <span class="legend-dot" style="background:${col};"></span>
        <span>Topik #${t.rank}:</span>
        <span class="legend-val">${t.count} (${t.percentage}%)</span>
      `;
      div.addEventListener("mouseenter", () => showTopicPopover(div, t, col));
      div.addEventListener("mouseleave", hideTopicPopover);
      div.addEventListener("click", () => scrollToTopicCard(t.rank));
      legendRow.appendChild(div);
    });
  }

  const dsLabel = document.getElementById("datasetStatsLabel");
  if (dsLabel) dsLabel.textContent = `${data.summary.total_rows.toLocaleString()} Komentar Masuk`;
}

// 3. TOPIC TILES
function renderTopicSummaryTiles(topics) {
  const container = document.getElementById("summaryTopicTiles");
  if (!container) return;
  container.innerHTML = "";

  topics.forEach(t => {
    const tile = document.createElement("div");
    tile.className = "topic-tile";
    tile.innerHTML = `
      <div class="tile-rank">Topik #${t.rank}</div>
      <div class="tile-title">${t.judul}</div>
      <div class="tile-count"><strong>${t.count}</strong> percakapan (${t.percentage}%)</div>
    `;
    container.appendChild(tile);
  });
}

function cleanDisplayText(str) {
  if (!str) return "";
  return String(str)
    .replace(/[*_`#]+/g, "")
    .replace(/^(?:judul\s*topik|audit\s*sentimen\s*(?:&|dan)?\s*pov|ringkasan\s*konteks(?:\s*kalimat)?|action\s*plan\s*strategis|rekomendasi\s*aksi\s*strategis)\s*:\s*/i, "")
    .replace(/\s+/g, " ")
    .trim();
}

// 4. TAB 2: TOPICS POV CARDS STACK (WORDTUNE READ STYLE)
function renderTopicsPOVStack(topics, containerId = "topicsListContainer") {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = "";

  topics.forEach(t => {
    const card = document.createElement("div");
    card.className = "topic-card";
    if (containerId === "overviewTopicsContainer") {
      card.id = `overview-topic-card-${t.rank}`;
    }

    // Safe keywords extraction
    const rawKws = t.keywords || t.top_words || [];
    const kwHtml = rawKws.map(w => {
      const term = w.term || w.word || w;
      const weight = w.weight !== undefined ? ` (${w.weight})` : '';
      return `<span class="badge-tag">${term}${weight}</span>`;
    }).join(" ");

    // Safe samples extraction
    const rawSamples = t.sample_records || t.raw_samples || [];
    const commentsHtml = rawSamples.map(s => {
      const sent = s.sentiment || s.label || 'neutral';
      const text = s.text || s.content || s['Full Text'] || '';
      return `
        <div class="comment-row">
          <span class="sent-tag ${sent.toLowerCase()}">${sent}</span>
          <span>${text}</span>
        </div>
      `;
    }).join("");

    const judulClean = cleanDisplayText(t.judul) || `Topik #${t.rank}`;
    const auditPov = cleanDisplayText(t.audit_pov) || "Audit POV tidak tersedia.";
    const ringkasanKonteks = cleanDisplayText(t.konteks || t.ringkasan_konteks) || "Konteks tidak tersedia.";
    const actionPlan = cleanDisplayText(t.action_plan) || "Rekomendasi aksi belum tersedia.";

    card.innerHTML = `
      <div class="topic-card-header">
        <div>
          <span class="tile-rank">Topik #${t.rank} &bull; NMF Topic ${t.cluster_id !== undefined ? t.cluster_id : t.rank}</span>
          <h3 class="topic-h-title">${judulClean}</h3>
        </div>
        <span class="topic-pill">${t.count} Percakapan (${t.percentage}%)</span>
      </div>

      <div style="margin-bottom:12px; display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
        <span style="font-size:0.75rem; color:#64748B; font-weight:700;">Kata Kunci Pembentuk:</span>
        ${kwHtml}
      </div>

      <div class="pov-grid">
        <div class="pov-box business">
          <div class="pov-lbl">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
            AUDIT SUDUT PANDANG BISNIS (POV)
          </div>
          <div class="pov-content">${auditPov}</div>
        </div>

        <div class="pov-box context">
          <div class="pov-lbl">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
            RINGKASAN KONTEKS &amp; AKAR MASALAH
          </div>
          <div class="pov-content">${ringkasanKonteks}</div>
        </div>

        <div class="pov-box action">
          <div class="pov-lbl">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.2 1.2 2h5.6c.2-.8.6-1.5 1.2-2A7 7 0 0 0 12 2z"/></svg>
            REKOMENDASI AKSI STRATEGIS
          </div>
          <div class="pov-content">${actionPlan}</div>
        </div>
      </div>

      <div class="comments-accordion">
        <button class="accordion-toggle" onclick="toggleComments(this)">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"/></svg>
          Lihat ${rawSamples.length} Sampel Kalimat Asli Warganet
        </button>
        <div class="accordion-body" style="display:none;">
          ${commentsHtml}
        </div>
      </div>
    `;

    container.appendChild(card);
  });
}

function toggleComments(btn) {
  const body = btn.nextElementSibling;
  if (!body) return;
  if (body.style.display === "none" || !body.style.display) {
    body.style.display = "flex";
    btn.innerHTML = `
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="18 15 12 9 6 15"/></svg>
      Tutup Sampel Kalimat Warganet
    `;
  } else {
    body.style.display = "none";
    btn.innerHTML = `
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"/></svg>
      Lihat Sampel Kalimat Asli Warganet
    `;
  }
}

// 5. DAPUR ALGORITMA (TAB 3)
function renderDapurAlgoritma(sum, topTfidf) {
  document.getElementById("dapurReconErr").textContent = sum.reconstruction_error;
  document.getElementById("dapurIter").textContent = sum.n_iter;
  document.getElementById("dapurVocab").textContent = sum.total_vocabulary ? sum.total_vocabulary.toLocaleString() : '0';
  document.getElementById("dapurSilhouette").textContent = typeof sum.silhouette_score === 'number' ? sum.silhouette_score.toFixed(3) : '0.00';

  document.getElementById("unigramPct").textContent = `${sum.unigram_count || 0} (${sum.unigram_pct || 0}%)`;
  document.getElementById("bigramPct").textContent = `${sum.bigram_count || 0} (${sum.bigram_pct || 0}%)`;

  const tbody = document.getElementById("tfidfTableBody");
  if (tbody && topTfidf) {
    tbody.innerHTML = "";
    topTfidf.forEach(item => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td style="font-weight:600;">${item.term}</td>
        <td><span class="badge-tag">${item.type}</span></td>
        <td style="font-family:'JetBrains Mono', monospace; font-weight:700; color:#3B82F6;">${item.score}</td>
      `;
      tbody.appendChild(tr);
    });
  }

  // TF-IDF Horizontal Bar Chart
  if (typeof ApexCharts !== 'undefined' && topTfidf) {
    if (charts.tfidfBar) {
      try { charts.tfidfBar.destroy(); } catch(e){}
    }
    const tfidfTerms = topTfidf.map(f => f.term).reverse();
    const tfidfScores = topTfidf.map(f => f.score).reverse();

    const tfidfOptions = {
      series: [{ name: 'Skor TF-IDF', data: tfidfScores }],
      chart: { type: 'bar', height: 320, fontFamily: 'Plus Jakarta Sans, sans-serif', toolbar: { show: false } },
      colors: ['#3B82F6'],
      plotOptions: { bar: { horizontal: true, borderRadius: 4, barHeight: '58%' } },
      dataLabels: { enabled: false },
      xaxis: { categories: tfidfTerms, title: { text: 'Rata-rata Bobot TF-IDF', style: { fontSize: '11px' } } }
    };
    charts.tfidfBar = new ApexCharts(document.querySelector("#chartTfidfBar"), tfidfOptions);
    charts.tfidfBar.render();
  }
}

// 6. DATA TABLE EXPLORER (TAB 4)
function renderTable(posts) {
  const tbody = document.getElementById("postsTableBody");
  if (!tbody || !posts) return;
  tbody.innerHTML = "";

  posts.forEach(p => {
    const tr = document.createElement("tr");
    const sent = p.Sentiment || p.sentiment || p.final_sentiment || p.label || "Netral";
    let badgeClass = "neutral";
    if (sent.toLowerCase().includes("pos")) badgeClass = "positive";
    if (sent.toLowerCase().includes("neg")) badgeClass = "negative";

    const topicName = p.Topik_AI || '-';
    const matchedTopic = currentData && Array.isArray(currentData.topics)
      ? currentData.topics.find(t => t.judul === topicName)
      : null;

    tr.innerHTML = `
      <td style="max-width:380px; line-height:1.45;">${escapeHtml(p['Full Text'] || p.content || p.text || '-')}</td>
      <td><span class="sent-tag ${badgeClass}">${escapeHtml(sent)}</span></td>
      <td><span class="topic-table-badge">${escapeHtml(topicName)}</span></td>
      <td style="font-size:0.78rem; color:#475569; max-width:300px;">${escapeHtml(cleanDisplayText(p.Audit_POV_AI) || '-')}</td>
    `;

    const topicBadge = tr.querySelector(".topic-table-badge");
    if (topicBadge && matchedTopic) {
      topicBadge.addEventListener("mouseenter", () => showTopicPopover(topicBadge, matchedTopic));
      topicBadge.addEventListener("mouseleave", hideTopicPopover);
    }

    tbody.appendChild(tr);
  });
}

function filterTable(keyword) {
  const term = keyword.toLowerCase();
  const rows = document.querySelectorAll("#postsTableBody tr");
  rows.forEach(r => {
    const text = r.textContent.toLowerCase();
    r.style.display = text.includes(term) ? "" : "none";
  });
}
