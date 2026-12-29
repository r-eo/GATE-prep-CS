/**
 * module.js (v1.0)
 * Dedicated single-module Notes page controller for module.html?sub=...&mod=...
 * - Fetches ONLY that module's payload via GET /api/notes-modules/{sub}/{mod}
 * - Left sticky Module Index rail switches between Module 1..6/7 pages cleanly
 * - Reuses the rich textbook reader (interleaved explain, callout, table, code,
 *   worked example, click-to-reveal try_it), formulas, niche triggers, key points,
 *   exam traps, quick examples, verified videos, and lazy-loaded filter-vols sheets.
 */

"use strict";

(function () {
  const G = window.GATE;

  const state = {
    subId: "",
    modId: "",
    modData: null,
    checks: {}
  };

  function isSafeYouTubeUrl(raw) {
    if (!raw || typeof raw !== "string") return false;
    try {
      const u = new URL(raw);
      return (
        u.protocol === "https:" &&
        (u.hostname === "www.youtube.com" || u.hostname === "youtube.com" || u.hostname === "youtu.be")
      );
    } catch {
      return false;
    }
  }

  function formatInline(text) {
    if (text === null || text === undefined || text === "") return "";
    const html = G.formatMarkdown(String(text)).trim();
    const match = html.match(/^<p class="md-p">([\s\S]*)<\/p>$/);
    return match ? match[1] : html;
  }

  function getTierBadgeClass(tierKey) {
    if (tierKey === "tier1") return "badge-tier1";
    if (tierKey === "high_yield") return "badge-high-yield";
    return "badge-tier2";
  }

  document.addEventListener("DOMContentLoaded", () => {
    state.checks = G.loadNotesChecks();
    G.initSharedModals({ getActiveSubject: () => state.subId });
    init();
  });

  async function init() {
    const params = new URLSearchParams(window.location.search);
    const subId = (params.get("sub") || "").trim();
    const modId = (params.get("mod") || "mod-1").trim();
    const root = document.getElementById("modulePageRoot");
    if (!root) return;

    if (!subId) {
      window.location.replace("notes.html");
      return;
    }

    state.subId = subId;
    state.modId = modId;

    try {
      const data = await G.fetchNotesModule(subId, modId);
      state.modData = data;
      renderModulePage(root, data);
    } catch (err) {
      console.error("Failed to load module notes:", err);
      root.innerHTML = `
        <div class="panel state-box state-box-error">
          Could not load Module Notes for <strong>${G.escapeHtml(subId)}</strong> / <strong>${G.escapeHtml(modId)}</strong>.
          <div class="state-actions">
            <a href="notes.html?sub=${encodeURIComponent(subId)}" class="btn btn-primary btn-sm">Back to Subject Modules</a>
            <a href="notes.html" class="btn btn-outline btn-sm">All Subjects</a>
          </div>
        </div>
      `;
    }
  }

  function renderModulePage(root, data) {
    const subId = data.subject_id || state.subId;
    const subjectIndexUrl = `notes.html?sub=${encodeURIComponent(subId)}`;
    const firstCh = Array.isArray(data.source_chapter_ids) && data.source_chapter_ids.length ? data.source_chapter_ids[0] : "";
    const pyqsUrl = firstCh
      ? `pyqs.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(firstCh)}`
      : `pyqs.html?sub=${encodeURIComponent(subId)}`;
    const drillsUrl = firstCh
      ? `workout.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(firstCh)}`
      : `workout.html?sub=${encodeURIComponent(subId)}`;

    document.title = `Module ${data.number}: ${data.title} | ${data.subject_name} | GATE CS 2027`;

    const orderItems = Array.isArray(data.must_know_order) ? data.must_know_order : [];
    const textbookTopics = Array.isArray(data.textbook_topics) ? data.textbook_topics : [];
    const formulas = Array.isArray(data.formulas) ? data.formulas : [];
    const niche = Array.isArray(data.niche_subtopics) ? data.niche_subtopics : [];
    const hwSections = Array.isArray(data.handwritten_sections) ? data.handwritten_sections : [];
    const traps = Array.isArray(data.traps) ? data.traps : [];
    const examples = Array.isArray(data.quick_examples) ? data.quick_examples : [];
    const videos = (Array.isArray(data.videos) ? data.videos : []).filter((v) => v && isSafeYouTubeUrl(v.url));
    const allModules = Array.isArray(data.all_modules) ? data.all_modules : [];

    const onPageLinks = [];
    if (orderItems.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-order">Checklist (${orderItems.length})</a>`);
    if (textbookTopics.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-textbook">Textbook Lessons (${textbookTopics.length})</a>`);
    if (formulas.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-formulas">Formulas (${formulas.length})</a>`);
    if (niche.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-niche">Niche Topics (${niche.length})</a>`);
    if (hwSections.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-points">Key Points (${hwSections.length})</a>`);
    if (traps.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-traps">Exam Traps (${traps.length})</a>`);
    if (examples.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-examples">Quick Examples (${examples.length})</a>`);
    if (videos.length) onPageLinks.push(`<a class="vc-rail-jump" href="#sec-videos">Video Lectures (${videos.length})</a>`);
    onPageLinks.push(`<a class="vc-rail-jump" href="#sec-ref-sheets">Reference Sheets</a>`);

    const railModulesHtml = allModules
      .map((m) => {
        const isActive = m.module_id === data.module_id;
        const href = `module.html?sub=${encodeURIComponent(subId)}&mod=${encodeURIComponent(m.module_id)}`;
        return `
          <a href="${href}" class="vc-rail-mod ${isActive ? "is-active" : ""}" ${isActive ? 'aria-current="page"' : ""}>
            <span class="vc-rail-mod-num">M${G.escapeHtml(String(m.number))}</span>
            <span class="vc-rail-mod-title">${G.escapeHtml(m.title)}</span>
          </a>
        `;
      })
      .join("");

    const prevMod = data.prev_module;
    const nextMod = data.next_module;

    root.innerHTML = `
      <nav class="vc-breadcrumbs" aria-label="Breadcrumb">
        <a href="index.html" class="vc-crumb-pill">Dashboard</a>
        <span class="vc-crumb-sep" aria-hidden="true">&raquo;</span>
        <a href="notes.html" class="vc-crumb-pill">All Subjects</a>
        <span class="vc-crumb-sep" aria-hidden="true">&raquo;</span>
        <a href="${subjectIndexUrl}" class="vc-crumb-pill">${G.escapeHtml(data.subject_name || subId)}</a>
        <span class="vc-crumb-sep" aria-hidden="true">&raquo;</span>
        <span class="vc-crumb-pill is-current">Module ${G.escapeHtml(String(data.number))}</span>
      </nav>

      <div class="vc-mobile-rail-bar">
        <button type="button" class="btn btn-outline btn-sm" id="toggleModuleRailBtn">Modules &amp; Index (${allModules.length})</button>
        <a href="${subjectIndexUrl}" class="btn btn-outline btn-sm">All Modules</a>
      </div>

      <div class="vc-reader-layout">
        <aside class="vc-index-rail" id="moduleIndexRail" aria-label="Subject module index">
          <div class="vc-rail-head">
            <a href="${subjectIndexUrl}" class="vc-rail-back">&larr; Back to ${G.escapeHtml(data.code || data.subject_name)} Index</a>
            <div class="vc-rail-subject">${G.escapeHtml(data.subject_name || subId)}</div>
          </div>

          <div class="vc-rail-group">
            <div class="vc-rail-group-label">Modules (${allModules.length})</div>
            <div class="vc-rail-mod-list">${railModulesHtml}</div>
          </div>

          <div class="vc-rail-group">
            <div class="vc-rail-group-label">On This Page</div>
            <nav class="vc-rail-jumps" aria-label="Sections in this module">${onPageLinks.join("")}</nav>
          </div>
        </aside>

        <article class="notebook-sheet vc-reader-sheet">
          <header class="notebook-header">
            <div class="vc-mod-header-top">
              <div class="notebook-badges">
                <span class="vc-module-badge">MODULE ${G.escapeHtml(String(data.number))} OF ${allModules.length}</span>
                <span class="badge ${getTierBadgeClass(data.tier)}">${G.escapeHtml(data.priority_label || "GATE CS")}</span>
                ${data.code ? `<span class="badge badge-mono">${G.escapeHtml(data.code)}</span>` : ""}
                <span class="vc-read-chip">${G.escapeHtml(String(data.est_minutes || 10))} min read</span>
              </div>
              <div class="study-toolbar-actions">
                <a href="${pyqsUrl}" class="btn btn-primary btn-sm">Module PYQs</a>
                <a href="${drillsUrl}" class="btn btn-secondary btn-sm">Practice Drills</a>
                <button type="button" class="btn btn-outline btn-sm" id="moduleAskAiBtn">Ask AI</button>
              </div>
            </div>
            <h1 class="notebook-title">${G.escapeHtml(data.title)}</h1>
            ${data.summary ? `<p class="notebook-hook">${formatInline(data.summary)}</p>` : ""}
          </header>

          ${renderOrderChecklist(orderItems)}
          ${renderTextbookSection(textbookTopics)}
          ${renderFormulasSection(formulas)}
          ${renderNicheSection(niche)}
          ${renderHandwrittenSection(hwSections)}
          ${renderTrapsSection(traps)}
          ${renderExamplesSection(examples)}
          ${renderVideosSection(videos)}

          <section id="sec-ref-sheets" class="nb-section">
            <details class="ref-sheets-drawer" id="refSheetsDrawer" data-sub-id="${G.escapeHtml(subId)}">
              <summary>Original filter-vols Reference Sheets (Click to load scanned PNG pages)</summary>
              <div class="ref-sheets-body" id="refSheetsBody">
                <p class="muted-text">Reference sheet PNGs load on demand when you open this drawer.</p>
              </div>
            </details>
          </section>

          <nav class="vc-sibling-nav vc-module-pager" aria-label="Previous and next module">
            ${prevMod
              ? `<a href="module.html?sub=${encodeURIComponent(subId)}&mod=${encodeURIComponent(prevMod.module_id)}" class="vc-sibling-link">&larr; <span><small>Module ${G.escapeHtml(String(prevMod.number))}</small><strong>${G.escapeHtml(prevMod.title)}</strong></span></a>`
              : `<a href="${subjectIndexUrl}" class="vc-sibling-link">&larr; <span><small>Subject Index</small><strong>All ${allModules.length} Modules</strong></span></a>`}
            <a href="${subjectIndexUrl}" class="btn btn-outline btn-sm">Index</a>
            ${nextMod
              ? `<a href="module.html?sub=${encodeURIComponent(subId)}&mod=${encodeURIComponent(nextMod.module_id)}" class="vc-sibling-link is-next"><span><small>Module ${G.escapeHtml(String(nextMod.number))}</small><strong>${G.escapeHtml(nextMod.title)}</strong></span> &rarr;</a>`
              : `<a href="${pyqsUrl}" class="vc-sibling-link is-next"><span><small>Finished Module ${G.escapeHtml(String(data.number))}</small><strong>Practice PYQs Now</strong></span> &rarr;</a>`}
          </nav>
        </article>
      </div>
    `;

    bindInteractions(root, data, subId, firstCh);
    G.renderKaTeX(root);
  }

  function bindInteractions(root, data, subId, firstCh) {
    const toggleBtn = document.getElementById("toggleModuleRailBtn");
    const rail = document.getElementById("moduleIndexRail");
    if (toggleBtn && rail) {
      toggleBtn.addEventListener("click", () => rail.classList.toggle("is-open"));
    }

    const askBtn = document.getElementById("moduleAskAiBtn");
    if (askBtn) {
      askBtn.addEventListener("click", () => {
        G.openAITutorForChapter(subId, `${data.subject_name}: ${data.title}`, firstCh || null);
      });
    }

    root.addEventListener("click", (e) => {
      const img = e.target.closest("[data-zoom-src]");
      if (img) {
        G.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCaption || img.alt);
      }
    });

    root.addEventListener("change", (e) => {
      const checkbox = e.target.closest(".order-check-input");
      if (!checkbox) return;
      const key = checkbox.dataset.checkKey;
      if (!key) return;
      if (checkbox.checked) state.checks[key] = true;
      else delete state.checks[key];
      G.saveNotesChecks(state.checks);
      const item = checkbox.closest(".order-check-item");
      if (item) item.classList.toggle("is-done", checkbox.checked);
    });

    const expandBtn = root.querySelector("[data-action='tb-expand-all']");
    const collapseBtn = root.querySelector("[data-action='tb-collapse-all']");
    if (expandBtn) {
      expandBtn.addEventListener("click", () => {
        root.querySelectorAll("details.tb-topic-card").forEach((d) => { d.open = true; });
      });
    }
    if (collapseBtn) {
      collapseBtn.addEventListener("click", () => {
        root.querySelectorAll("details.tb-topic-card").forEach((d) => { d.open = false; });
      });
    }
    root.querySelectorAll(".tb-toc-link").forEach((link) => {
      link.addEventListener("click", () => {
        const targetId = link.getAttribute("href")?.slice(1);
        if (!targetId) return;
        const target = document.getElementById(targetId);
        if (target && target.tagName === "DETAILS") target.open = true;
      });
    });

    root.querySelectorAll("details.tb-tryit-reveal").forEach((detailsEl) => {
      const summary = detailsEl.querySelector("summary");
      if (!summary) return;
      detailsEl.addEventListener("toggle", () => {
        summary.textContent = detailsEl.open ? "Hide Answer & Explanation" : "Check Answer & Explanation";
      });
    });

    bindRefSheetsDrawer(subId, data.source_chapter_ids || [], data.title);
  }

  function renderOrderChecklist(items) {
    if (!items.length) return "";
    return `
      <section id="sec-order" class="nb-section">
        <div class="nb-section-head">
          <h2 class="nb-section-title">Module Study Checklist</h2>
          <span class="nb-section-hint">Tick items as you finish them (saved locally)</span>
        </div>
        <ul class="order-checklist">
          ${items
            .map((item, idx) => {
              const key = item.key || "";
              const done = Boolean(state.checks[key]);
              const cleanText = String(item.text || "").replace(/^\s*\d+[.)]\s+/, "");
              return `
                <li class="order-check-item ${done ? "is-done" : ""}">
                  <label class="order-check-label">
                    <input type="checkbox" class="order-check-input" data-check-key="${G.escapeHtml(key)}" ${done ? "checked" : ""}>
                    <span class="order-check-text"><strong>${idx + 1}.</strong> ${formatInline(cleanText)}</span>
                  </label>
                </li>
              `;
            })
            .join("")}
        </ul>
      </section>
    `;
  }

  function getCalloutTone(label) {
    const l = String(label || "").toLowerCase();
    if (l.includes("watch") || l.includes("trap") || l.includes("careful") || l.includes("mistake")) return "is-warn";
    if (l.includes("shortcut") || l.includes("tip") || l.includes("trick")) return "is-tip";
    if (l.includes("analogy") || l.includes("think") || l.includes("intuition")) return "is-analogy";
    return "is-idea";
  }

  function renderTextbookBlock(block) {
    if (!block || typeof block !== "object") return "";
    const type = String(block.type || "").toLowerCase();

    if (type === "explain") {
      return `
        <div class="tb-explain">
          ${block.heading ? `<h4 class="tb-block-heading">${formatInline(block.heading)}</h4>` : ""}
          <div class="tb-prose">${G.formatMarkdown(String(block.body || ""))}</div>
        </div>
      `;
    }
    if (type === "callout") {
      return `
        <aside class="tb-callout ${getCalloutTone(block.label)}">
          <div class="tb-callout-label">${G.escapeHtml(block.label || "Key Idea")}</div>
          <div class="tb-callout-body">${G.formatMarkdown(String(block.body || ""))}</div>
        </aside>
      `;
    }
    if (type === "formula") {
      const vars = Array.isArray(block.variables) ? block.variables : [];
      return `
        <div class="tb-formula-box">
          <div class="tb-formula-head">
            <span class="tb-formula-badge">Key Formula</span>
            ${block.title ? `<h4 class="tb-formula-title">${formatInline(block.title)}</h4>` : ""}
          </div>
          ${block.latex ? `<div class="tb-formula-math">${G.escapeHtml(String(block.latex))}</div>` : ""}
          ${block.meaning ? `<p class="tb-formula-meaning">${formatInline(String(block.meaning))}</p>` : ""}
          ${vars.length
            ? `<div class="tb-formula-vars">${vars
                .map(
                  (v) =>
                    `<div class="tb-formula-var"><span class="tb-var-sym">${formatInline(String(v.symbol || ""))}</span><span class="tb-var-desc">${formatInline(String(v.meaning || ""))}</span></div>`
                )
                .join("")}</div>`
            : ""}
          ${block.tip ? `<div class="tb-formula-tip"><strong>Quick tip:</strong> ${formatInline(String(block.tip))}</div>` : ""}
        </div>
      `;
    }
    if (type === "code") {
      return `
        <div class="tb-code-wrap">
          ${block.label ? `<div class="tb-code-label">${G.escapeHtml(block.label)}</div>` : ""}
          <pre class="tb-code-pre"><code>${G.escapeHtml(String(block.code || ""))}</code></pre>
        </div>
      `;
    }
    if (type === "table") {
      const headers = Array.isArray(block.headers) ? block.headers : [];
      const rows = Array.isArray(block.rows) ? block.rows : [];
      if (!headers.length && !rows.length) return "";
      return `
        <div class="tb-table-block">
          ${block.heading ? `<div class="tb-table-heading">${formatInline(block.heading)}</div>` : ""}
          <div class="table-wrap">
            <table class="var-table tb-compare-table">
              ${headers.length ? `<thead><tr>${headers.map((h) => `<th>${formatInline(h)}</th>`).join("")}</tr></thead>` : ""}
              <tbody>
                ${rows.map((r) => `<tr>${(Array.isArray(r) ? r : []).map((cell) => `<td>${formatInline(cell)}</td>`).join("")}</tr>`).join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;
    }
    if (type === "example") {
      const steps = Array.isArray(block.walkthrough) ? block.walkthrough : [];
      return `
        <article class="tb-example">
          <div class="tb-example-head">
            <span class="tb-example-badge">Worked Example</span>
            <h4 class="tb-example-title">${formatInline(block.title || "Example")}</h4>
          </div>
          ${block.problem ? `<div class="tb-example-problem">${G.formatMarkdown(String(block.problem))}</div>` : ""}
          ${steps.length
            ? `
              <div class="tb-example-steps-label">Step-by-step walkthrough</div>
              <ol class="tb-example-steps">
                ${steps.map((st, i) => `<li class="tb-example-step"><span class="tb-step-num">${i + 1}</span><div class="tb-step-text">${G.formatMarkdown(String(st))}</div></li>`).join("")}
              </ol>
            `
            : ""}
          ${block.answer ? `<div class="tb-example-answer"><span class="tb-answer-label">Answer</span><div class="tb-answer-text">${formatInline(block.answer)}</div></div>` : ""}
          ${block.takeaway ? `<div class="tb-example-takeaway"><strong>Why this matters:</strong> ${formatInline(block.takeaway)}</div>` : ""}
        </article>
      `;
    }
    if (type === "try_it") {
      return `
        <div class="tb-tryit">
          <div class="tb-tryit-head">Try It Yourself</div>
          <div class="tb-tryit-prompt">${G.formatMarkdown(String(block.prompt || ""))}</div>
          ${block.hint ? `<div class="tb-tryit-hint"><strong>Hint:</strong> ${formatInline(block.hint)}</div>` : ""}
          ${block.solution
            ? `
              <details class="tb-tryit-reveal">
                <summary>Check Answer &amp; Explanation</summary>
                <div class="tb-tryit-solution">${G.formatMarkdown(String(block.solution))}</div>
              </details>
            `
            : ""}
        </div>
      `;
    }
    return "";
  }

  function renderTextbookSection(topics) {
    if (!topics.length) return "";
    const tocLinks = topics
      .map((t, i) => {
        const anchor = `topic-${String(t.topic_id || `t${i + 1}`).replace(/[^a-zA-Z0-9_-]/g, "")}`;
        return `<a class="tb-toc-link" href="#${G.escapeHtml(anchor)}">${G.escapeHtml(`${i + 1}. ${t.title || "Topic"}`)}</a>`;
      })
      .join("");

    return `
      <section id="sec-textbook" class="nb-section">
        <div class="nb-section-head">
          <div>
            <h2 class="nb-section-title">Textbook Lessons (${topics.length})</h2>
            <span class="nb-section-hint">Plain-English explanations with worked examples &amp; self-checks in between</span>
          </div>
          <div class="tb-controls">
            <button type="button" class="btn btn-outline btn-sm" data-action="tb-expand-all">Expand All</button>
            <button type="button" class="btn btn-outline btn-sm" data-action="tb-collapse-all">Collapse All</button>
          </div>
        </div>
        ${topics.length > 1 ? `<nav class="tb-toc" aria-label="Lessons in this module">${tocLinks}</nav>` : ""}
        <div class="tb-topics-stack">
          ${topics
            .map((t, i) => {
              const anchor = `topic-${String(t.topic_id || `t${i + 1}`).replace(/[^a-zA-Z0-9_-]/g, "")}`;
              const blocks = Array.isArray(t.blocks) ? t.blocks : [];
              return `
                <details class="tb-topic-card" id="${G.escapeHtml(anchor)}" open>
                  <summary class="tb-topic-summary">
                    <div class="tb-topic-summary-main">
                      <span class="tb-topic-num">Lesson ${i + 1}</span>
                      <h3 class="tb-topic-title">${formatInline(t.title || `Lesson ${i + 1}`)}</h3>
                    </div>
                    <div class="tb-topic-meta">
                      ${t.difficulty ? `<span class="badge badge-mono">${G.escapeHtml(t.difficulty)}</span>` : ""}
                      ${t.est_minutes ? `<span class="tb-topic-time">${G.escapeHtml(String(t.est_minutes))} min read</span>` : ""}
                    </div>
                  </summary>
                  <div class="tb-topic-body">
                    ${t.big_idea ? `<p class="tb-big-idea"><strong>The big idea:</strong> ${formatInline(t.big_idea)}</p>` : ""}
                    <div class="tb-topic-meta-strip">
                      ${t.textbook_ref ? `<span class="tb-textbook-ref"><strong>Textbook:</strong> ${G.escapeHtml(t.textbook_ref)}</span>` : ""}
                      ${t.pyq_focus ? `<span class="tb-pyq-focus"><strong>Covers PYQ subtopics:</strong> ${G.escapeHtml(t.pyq_focus)}</span>` : ""}
                    </div>
                    <div class="tb-blocks">${blocks.map(renderTextbookBlock).join("")}</div>
                    ${t.how_gate_asks_it
                      ? `
                        <div class="tb-gate-bridge">
                          <div class="tb-gate-bridge-label">How GATE Asks This</div>
                          <div class="tb-gate-bridge-body">${G.formatMarkdown(String(t.how_gate_asks_it))}</div>
                        </div>
                      `
                      : ""}
                  </div>
                </details>
              `;
            })
            .join("")}
        </div>
      </section>
    `;
  }

  function renderFormulasSection(formulas) {
    if (!formulas.length) return "";
    return `
      <section id="sec-formulas" class="nb-section">
        <div class="nb-section-head">
          <h2 class="nb-section-title">Formula Breakdown Cards (${formulas.length})</h2>
          <span class="nb-section-hint">Formula &rarr; every variable &rarr; twists &rarr; partial uses</span>
        </div>
        <div class="formula-stack">
          ${formulas
            .map((f, idx) => {
              const vars = Array.isArray(f.variables) ? f.variables : [];
              const twists = Array.isArray(f.twists) ? f.twists : [];
              const partials = Array.isArray(f.partial_uses) ? f.partial_uses : [];
              return `
                <article class="formula-card">
                  <div class="formula-card-head">
                    <span class="formula-index">F${idx + 1}</span>
                    <h3 class="formula-name">${formatInline(f.name)}</h3>
                  </div>
                  ${f.latex ? `<div class="formula-display">${G.escapeHtml(f.latex)}</div>` : ""}
                  ${vars.length
                    ? `<div class="table-wrap"><table class="var-table"><thead><tr><th style="width:110px;">Symbol</th><th>Meaning</th><th style="width:34%;">Constraint / Unit</th></tr></thead><tbody>${vars.map((v) => `<tr><td class="var-symbol-cell">${formatInline(v.symbol)}</td><td>${formatInline(v.meaning)}</td><td class="var-constraint-cell">${formatInline(v.constraint || "—")}</td></tr>`).join("")}</tbody></table></div>`
                    : ""}
                  ${twists.length
                    ? `<div><div class="formula-subhead">Formula Twists &amp; Sub-Formulas</div><div class="twists-grid">${twists.map((tw) => `<div class="twist-card"><div class="twist-label">${formatInline(tw.label)}</div>${tw.derived_latex ? `<div class="twist-math">${G.escapeHtml(tw.derived_latex)}</div>` : ""}${tw.when_used ? `<div class="twist-when">${formatInline(tw.when_used)}</div>` : ""}</div>`).join("")}</div></div>`
                    : ""}
                  ${partials.length
                    ? `<div class="partial-uses-box"><div class="partial-uses-title">Partial-Formula Uses &amp; Shortcuts</div><ul class="partial-uses-list">${partials.map((p) => `<li>${formatInline(p)}</li>`).join("")}</ul></div>`
                    : ""}
                </article>
              `;
            })
            .join("")}
        </div>
      </section>
    `;
  }

  function renderNicheSection(items) {
    if (!items.length) return "";
    return `
      <section id="sec-niche" class="nb-section">
        <div class="nb-section-head">
          <h2 class="nb-section-title">Niche Sub-Topics &amp; Triggers (${items.length})</h2>
          <span class="nb-section-hint">Spot the phrasing &rarr; apply the exact rule</span>
        </div>
        <div class="niche-grid">
          ${items
            .map((n) => `
              <article class="niche-card">
                <h3 class="niche-title">${formatInline(n.title)}</h3>
                ${n.trigger_in_question ? `<div class="niche-row"><span class="niche-tag">Trigger</span>${formatInline(n.trigger_in_question)}</div>` : ""}
                ${n.exact_rule ? `<div class="niche-row"><span class="niche-tag">Rule</span>${formatInline(n.exact_rule)}</div>` : ""}
                ${n.mini_example ? `<div class="niche-example"><span class="niche-tag">Mini Example</span>${formatInline(n.mini_example)}</div>` : ""}
              </article>
            `)
            .join("")}
        </div>
      </section>
    `;
  }

  function renderHandwrittenSection(sections) {
    if (!sections.length) return "";
    return `
      <section id="sec-points" class="nb-section">
        <div class="nb-section-head">
          <h2 class="nb-section-title">Quick Revision Points (${sections.length})</h2>
          <span class="nb-section-hint">Fast recall cues for this module</span>
        </div>
        <div class="handwritten-grid">
          ${sections
            .map((sec) => `
              <article class="hw-group-card">
                <h3 class="hw-group-heading">${formatInline(sec.heading || "Key Points")}</h3>
                <ul class="hw-points-list">${(Array.isArray(sec.points) ? sec.points : []).map((pt) => `<li class="hw-point-item">${formatInline(pt)}</li>`).join("")}</ul>
              </article>
            `)
            .join("")}
        </div>
      </section>
    `;
  }

  function renderTrapsSection(traps) {
    if (!traps.length) return "";
    return `
      <section id="sec-traps" class="nb-section">
        <div class="nb-section-head">
          <h2 class="nb-section-title">Exam Traps: Mistake vs Reality (${traps.length})</h2>
          <span class="nb-section-hint">Check before locking your answer</span>
        </div>
        <div class="traps-stack">
          ${traps
            .map((tr) => `
              <article class="trap-card">
                <div class="trap-compare">
                  <div class="trap-col is-mistake"><div class="trap-col-label">Common Mistake</div><div>${formatInline(tr.mistake)}</div></div>
                  <div class="trap-col is-reality"><div class="trap-col-label">Reality</div><div>${formatInline(tr.reality)}</div></div>
                </div>
                ${tr.quick_check ? `<div class="trap-check"><strong>Quick Check:</strong> ${formatInline(tr.quick_check)}</div>` : ""}
              </article>
            `)
            .join("")}
        </div>
      </section>
    `;
  }

  function renderExamplesSection(examples) {
    if (!examples.length) return "";
    return `
      <section id="sec-examples" class="nb-section">
        <div class="nb-section-head">
          <h2 class="nb-section-title">Rapid Recap Examples (${examples.length})</h2>
          <span class="nb-section-hint">Short pattern drills to review before the exam</span>
        </div>
        <div class="examples-grid">
          ${examples
            .map((ex) => {
              const lines = Array.isArray(ex.solution_lines) ? ex.solution_lines : [];
              return `
                <article class="qe-card">
                  <h3 class="qe-title">${formatInline(ex.title)}</h3>
                  ${ex.problem ? `<div class="qe-problem">${formatInline(ex.problem)}</div>` : ""}
                  ${lines.length ? `<ol class="qe-steps">${lines.map((line, i) => `<li class="qe-step-chip"><span class="qe-step-num">${i + 1}</span><span>${formatInline(line)}</span></li>`).join("")}</ol>` : ""}
                </article>
              `;
            })
            .join("")}
        </div>
      </section>
    `;
  }

  function renderVideosSection(videos) {
    if (!videos.length) return "";
    return `
      <section id="sec-videos" class="nb-section">
        <div class="nb-section-head">
          <h2 class="nb-section-title">Video Lectures for This Module (${videos.length})</h2>
          <span class="nb-section-hint">Topic-specific YouTube lectures — opens in a new tab</span>
        </div>
        <div class="video-links-grid">
          ${videos
            .map((v) => {
              const mins = Number(v.length_min);
              const badgeText = Number.isFinite(mins) && mins > 0 ? `${Math.round(mins)} min` : "Video";
              return `
                <a class="video-link-card" href="${G.escapeHtml(v.url)}" target="_blank" rel="noopener noreferrer">
                  <div class="video-link-top">
                    <span class="video-topic-tag">${G.escapeHtml(v.topic || "Lecture")}</span>
                    <span class="badge badge-mono">${G.escapeHtml(badgeText)}</span>
                  </div>
                  <div class="video-link-title">${G.escapeHtml(v.title || v.topic || "Watch on YouTube")}</div>
                  <div class="video-link-meta">
                    <span>${G.escapeHtml(v.channel || "YouTube")}</span>
                    <span class="video-open-label">Watch</span>
                  </div>
                </a>
              `;
            })
            .join("")}
        </div>
      </section>
    `;
  }

  function bindRefSheetsDrawer(subId, sourceChapterIds, moduleTitle) {
    const drawer = document.getElementById("refSheetsDrawer");
    const body = document.getElementById("refSheetsBody");
    if (!drawer || !body) return;

    drawer.addEventListener("toggle", async () => {
      if (!drawer.open || drawer.dataset.loaded === "true") return;
      body.innerHTML = `<div class="muted-text">Loading original reference sheet pages...</div>`;
      try {
        const notesData = await G.fetchOriginalNotes(subId);
        const chapters = Array.isArray(notesData.chapters) ? notesData.chapters : [];
        const matched = chapters.filter((c) => sourceChapterIds.includes(c.chapter_id));
        const targets = matched.length ? matched : chapters.slice(0, 1);
        const pages = [];
        targets.forEach((c) => {
          (Array.isArray(c.study_pages) ? c.study_pages : []).filter(G.isSafeAssetUrl).forEach((src) => {
            pages.push({ src, chTitle: c.title || moduleTitle });
          });
        });

        if (!pages.length) {
          body.innerHTML = `<p class="muted-text">No scanned reference sheets are attached to this module.</p>`;
          drawer.dataset.loaded = "true";
          return;
        }

        body.innerHTML = `
          <div class="study-pages-grid">
            ${pages
              .map(
                (p, i) => `
                  <figure class="study-page-figure">
                    <figcaption class="study-page-figcaption">
                      <span>${G.escapeHtml(p.chTitle)} — Sheet ${i + 1} of ${pages.length}</span>
                      <span>Click image to zoom</span>
                    </figcaption>
                    <img
                      src="${G.encodeSafeUrl(p.src)}"
                      alt="${G.escapeHtml(p.chTitle)} reference sheet ${i + 1}"
                      loading="lazy"
                      decoding="async"
                      class="zoomable-img"
                      data-zoom-src="${G.encodeSafeUrl(p.src)}"
                      data-zoom-caption="${G.escapeHtml(`${p.chTitle} — Sheet ${i + 1}/${pages.length}`)}"
                    >
                  </figure>
                `
              )
              .join("")}
          </div>
        `;
        G.bindImageErrors(body);
        drawer.dataset.loaded = "true";
      } catch (err) {
        console.error("Failed to load reference sheets:", err);
        body.innerHTML = `<p class="muted-text text-error">Could not load original reference sheets.</p>`;
      }
    });
  }
})();
