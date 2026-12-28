/**
 * notes.js
 * Handwritten-Feel Revision Notebook controller for notes.html.
 * - Fetches GET /api/notebook/{subject_id}
 * - Lazily fetches GET /api/notes/{subject_id} ONLY when the collapsible
 *   "Original filter-vols Reference Sheets" PNG drawer is opened.
 * - Displays NO workout questions — only bottom links to pyqs.html & workout.html.
 * - Offline KaTeX + DOMPurify + Lightbox zoom + zero inline JS handlers.
 */

"use strict";

(function () {
  const G = window.GATE;

  const state = {
    subjects: [],
    currentSubject: "",
    notebook: null,
    videoLinks: {},
    activeChapterIdx: 0,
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

  async function loadVideoLinks() {
    try {
      const res = await fetch("assets/data/video_links.json?v=2.0", { cache: "no-cache" });
      if (!res.ok) return {};
      const data = await res.json();
      return data && typeof data === "object" ? data : {};
    } catch {
      return {};
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    state.checks = G.loadNotesChecks();
    G.initSharedModals({ getActiveSubject: () => state.currentSubject });
    initNotesPage();
  });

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

  function sortSubjectsByPriority(subjects) {
    return subjects.slice().sort((a, b) => G.getSubjectSortRank(a.id) - G.getSubjectSortRank(b.id));
  }

  function populateSubjectSelect(selectEl, subjects, selectedId) {
    if (!selectEl) return;
    const grouped = new Map(G.TIER_DEFS.map((t) => [t.key, { meta: t, items: [] }]));
    sortSubjectsByPriority(subjects).forEach((s) => {
      const k = G.getTierKey(s);
      if (!grouped.has(k)) grouped.set(k, { meta: G.getTierMeta(k), items: [] });
      grouped.get(k).items.push(s);
    });

    selectEl.innerHTML = Array.from(grouped.values())
      .filter((g) => g.items.length > 0)
      .map(
        (g) => `
          <optgroup label="${G.escapeHtml(g.meta.shortLabel)}">
            ${g.items
              .map((s) => {
                const label = s.code ? `${s.code} — ${s.name}` : s.name;
                return `<option value="${G.escapeHtml(s.id)}" ${s.id === selectedId ? "selected" : ""}>${G.escapeHtml(label)}</option>`;
              })
              .join("")}
          </optgroup>
        `
      )
      .join("");
  }

  async function initNotesPage() {
    const params = new URLSearchParams(window.location.search);
    let subId = params.get("sub") || "";
    const chParam = params.get("ch") || "";

    const selectEl = document.getElementById("notesSubjectSelect");
    const askBtn = document.getElementById("notesAskAiBtn");
    const chapterNav = document.getElementById("notesChapterNav");
    const notebookBody = document.getElementById("notebookBody");

    try {
      const [data, videos] = await Promise.all([G.fetchSubjects(), loadVideoLinks()]);
      state.videoLinks = videos;
      state.subjects = sortSubjectsByPriority(Array.isArray(data.subjects) ? data.subjects : []);
      if (!subId && state.subjects.length) {
        subId = state.subjects[0].id;
      }

      populateSubjectSelect(selectEl, state.subjects, subId);

      if (selectEl) {
        selectEl.addEventListener("change", () => {
          const nextSub = selectEl.value;
          if (!nextSub) return;
          G.updateUrlParams({ sub: nextSub, ch: "" });
          loadNotebookSubject(nextSub, "").catch(showLoadError);
        });
      }

      if (askBtn) {
        askBtn.addEventListener("click", () => {
          if (!state.notebook) return;
          const ch = (state.notebook.chapters || [])[state.activeChapterIdx];
          G.openAITutorForChapter(
            state.notebook.subject_id || state.currentSubject,
            ch ? ch.title : state.notebook.subject_name,
            ch ? ch.chapter_id : null
          );
        });
      }

      if (chapterNav) {
        chapterNav.addEventListener("click", (e) => {
          const tab = e.target.closest("[data-ch-idx]");
          if (!tab) return;
          switchChapter(Number(tab.dataset.chIdx), true);
        });
      }

      if (notebookBody) {
        notebookBody.addEventListener("click", (e) => {
          const img = e.target.closest("[data-zoom-src]");
          if (img) {
            G.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCaption || img.alt);
            return;
          }
          const aiTrigger = e.target.closest("[data-action='ask-chapter-ai']");
          if (aiTrigger) {
            G.openAITutorForChapter(
              aiTrigger.dataset.subId,
              aiTrigger.dataset.chTitle,
              aiTrigger.dataset.chId
            );
          }
        });

        notebookBody.addEventListener("change", (e) => {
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
      }

      if (subId) {
        await loadNotebookSubject(subId, chParam);
      } else if (notebookBody) {
        notebookBody.innerHTML = `<div class="panel state-box">No subjects available.</div>`;
      }
    } catch (err) {
      showLoadError(err);
    }
  }

  function showLoadError(err) {
    console.error("Failed to load revision notebook:", err);
    const body = document.getElementById("notebookBody");
    if (body) {
      body.innerHTML = `<div class="panel state-box state-box-error">Failed to load revision notes from backend API. Make sure the FastAPI server is running.</div>`;
    }
  }

  async function loadNotebookSubject(subId, targetChapterId) {
    const body = document.getElementById("notebookBody");
    if (body) {
      body.innerHTML = `<div class="panel state-box">Opening revision notebook...</div>`;
    }

    const nb = await G.fetchNotebook(subId);
    state.notebook = nb;
    state.currentSubject = nb.subject_id || subId;

    const selectEl = document.getElementById("notesSubjectSelect");
    const titleEl = document.getElementById("notesTitle");
    const metaEl = document.getElementById("notesMeta");

    if (selectEl) selectEl.value = state.currentSubject;
    if (titleEl) titleEl.textContent = nb.subject_name || subId;

    const tierKey = G.getTierKey(nb);
    const priorityLabel = nb.priority_label || G.getTierMeta(tierKey).shortLabel;
    if (metaEl) {
      const parts = [
        `<span class="badge ${getTierBadgeClass(tierKey)}">${G.escapeHtml(priorityLabel)}</span>`
      ];
      if (nb.code) parts.push(`<span>Code: <strong class="badge-mono">${G.escapeHtml(nb.code)}</strong></span>`);
      if (nb.weightage) parts.push(`<span>Weightage: <strong>${G.escapeHtml(nb.weightage)}</strong></span>`);
      if (Array.isArray(nb.chapters)) parts.push(`<span>${nb.chapters.length} chapter${nb.chapters.length === 1 ? "" : "s"}</span>`);
      metaEl.innerHTML = parts.join("");
    }

    const chapters = Array.isArray(nb.chapters) ? nb.chapters : [];
    let initialIdx = 0;
    if (targetChapterId) {
      const found = chapters.findIndex((c) => c.chapter_id === targetChapterId);
      if (found >= 0) initialIdx = found;
    }

    renderChapterTabs(chapters, initialIdx);
    switchChapter(initialIdx, false);
  }

  function renderChapterTabs(chapters, activeIdx) {
    const nav = document.getElementById("notesChapterNav");
    if (!nav) return;
    if (chapters.length <= 1) {
      nav.innerHTML = "";
      return;
    }

    nav.innerHTML = chapters
      .map(
        (ch, idx) => `
          <button type="button" role="tab" class="chapter-tab ${idx === activeIdx ? "active" : ""}" aria-selected="${idx === activeIdx ? "true" : "false"}" data-ch-idx="${idx}">
            <span>${idx + 1}. ${G.escapeHtml(ch.title)}</span>
          </button>
        `
      )
      .join("");
  }

  function switchChapter(idx, syncUrl) {
    const nb = state.notebook;
    const chapters = Array.isArray(nb?.chapters) ? nb.chapters : [];
    const container = document.getElementById("notebookBody");
    if (!container) return;

    if (!chapters.length) {
      container.innerHTML = `<div class="panel state-box">No revision notebook chapters found for this subject.</div>`;
      return;
    }

    const safeIdx = Math.max(0, Math.min(idx, chapters.length - 1));
    state.activeChapterIdx = safeIdx;
    const ch = chapters[safeIdx];
    const subId = nb.subject_id || state.currentSubject;
    const tierKey = G.getTierKey(nb);
    const priorityLabel = nb.priority_label || G.getTierMeta(tierKey).shortLabel;

    document.querySelectorAll("#notesChapterNav .chapter-tab").forEach((btn, i) => {
      const isActive = i === safeIdx;
      btn.classList.toggle("active", isActive);
      btn.setAttribute("aria-selected", isActive ? "true" : "false");
    });

    if (syncUrl) {
      G.updateUrlParams({ sub: subId, ch: ch.chapter_id });
    }

    const pyqsUrl = `pyqs.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(ch.chapter_id)}`;
    const drillsUrl = `workout.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(ch.chapter_id)}`;

    const pyqsLink = document.getElementById("notesPyqsLink");
    const drillsLink = document.getElementById("notesDrillsLink");
    if (pyqsLink) pyqsLink.href = pyqsUrl;
    if (drillsLink) drillsLink.href = drillsUrl;

    const formulas = Array.isArray(ch.formulas) ? ch.formulas : [];
    const niche = Array.isArray(ch.niche_subtopics) ? ch.niche_subtopics : [];
    const hwSections = Array.isArray(ch.handwritten_sections) ? ch.handwritten_sections : [];
    const traps = Array.isArray(ch.traps) ? ch.traps : [];
    const examples = Array.isArray(ch.quick_examples) ? ch.quick_examples : [];
    const orderItems = Array.isArray(ch.must_know_order) ? ch.must_know_order : [];
    const textbookTopics = Array.isArray(ch.textbook_topics) ? ch.textbook_topics : [];
    const videos = (state.videoLinks[subId] && Array.isArray(state.videoLinks[subId][ch.chapter_id]))
      ? state.videoLinks[subId][ch.chapter_id].filter((v) => v && isSafeYouTubeUrl(v.url))
      : [];

    const jumpPills = [];
    if (orderItems.length) jumpPills.push(`<a class="jump-pill" href="#sec-order">Must-Know Order</a>`);
    if (textbookTopics.length) jumpPills.push(`<a class="jump-pill jump-pill-primary" href="#sec-textbook">Textbook Guide (${textbookTopics.length} topics)</a>`);
    if (videos.length) jumpPills.push(`<a class="jump-pill" href="#sec-videos">Video Lectures (${videos.length})</a>`);
    if (formulas.length) jumpPills.push(`<a class="jump-pill" href="#sec-formulas">Formulas (${formulas.length})</a>`);
    if (niche.length) jumpPills.push(`<a class="jump-pill" href="#sec-niche">Niche Topics (${niche.length})</a>`);
    if (hwSections.length) jumpPills.push(`<a class="jump-pill" href="#sec-points">Key Points (${hwSections.length})</a>`);
    if (traps.length) jumpPills.push(`<a class="jump-pill" href="#sec-traps">Exam Traps (${traps.length})</a>`);
    if (examples.length) jumpPills.push(`<a class="jump-pill" href="#sec-examples">Quick Examples (${examples.length})</a>`);
    jumpPills.push(`<a class="jump-pill" href="#sec-ref-sheets">Reference Sheets</a>`);

    container.innerHTML = `
      <article class="notebook-sheet">
        <header class="notebook-header">
          <div class="notebook-badges">
            <span class="badge ${getTierBadgeClass(tierKey)}">${G.escapeHtml(priorityLabel)}</span>
            ${nb.code ? `<span class="badge badge-mono">${G.escapeHtml(nb.code)}</span>` : ""}
            ${nb.weightage ? `<span class="badge badge-mono">${G.escapeHtml(nb.weightage)}</span>` : ""}
          </div>
          <h2 class="notebook-title">${G.escapeHtml(ch.title)}</h2>
          ${ch.one_line_hook ? `<p class="notebook-hook">${formatInline(ch.one_line_hook)}</p>` : ""}
          <nav class="notebook-jump-bar" aria-label="Jump to section">
            ${jumpPills.join("")}
          </nav>
        </header>

        ${renderOrderChecklist(ch.chapter_id, orderItems)}
        ${renderTextbookSection(textbookTopics)}
        ${renderVideosSection(videos)}
        ${renderFormulasSection(formulas)}
        ${renderNicheSection(niche)}
        ${renderHandwrittenSection(hwSections)}
        ${renderTrapsSection(traps)}
        ${renderExamplesSection(examples)}

        <section id="sec-ref-sheets" class="nb-section">
          <details class="ref-sheets-drawer" id="refSheetsDrawer" data-sub-id="${G.escapeHtml(subId)}" data-ch-id="${G.escapeHtml(ch.chapter_id)}">
            <summary>Original filter-vols Reference Sheets (Click to load scanned PNG pages)</summary>
            <div class="ref-sheets-body" id="refSheetsBody">
              <p class="muted-text">Reference sheet PNGs load on demand when you open this drawer.</p>
            </div>
          </details>
        </section>

        <div class="notebook-footer-cta">
          <span class="notebook-footer-text">Finished revising ${G.escapeHtml(ch.title)}? Move straight to practice:</span>
          <div class="notebook-footer-actions">
            <a href="${pyqsUrl}" class="btn btn-primary btn-sm">Practice Chapter PYQs →</a>
            <a href="${drillsUrl}" class="btn btn-secondary btn-sm">Open Practice Drills →</a>
            <button type="button" class="btn btn-outline btn-sm" data-action="ask-chapter-ai" data-sub-id="${G.escapeHtml(subId)}" data-ch-id="${G.escapeHtml(ch.chapter_id)}" data-ch-title="${G.escapeHtml(ch.title)}">Ask Gemini AI</button>
          </div>
        </div>
      </article>
    `;

    bindRefSheetsDrawer(ch.title);
    bindTextbookControls(container);
    G.renderKaTeX(container);
  }

  function bindTextbookControls(container) {
    const expandBtn = container.querySelector("[data-action='tb-expand-all']");
    const collapseBtn = container.querySelector("[data-action='tb-collapse-all']");
    if (expandBtn) {
      expandBtn.addEventListener("click", () => {
        container.querySelectorAll("details.tb-topic-card").forEach((d) => { d.open = true; });
      });
    }
    if (collapseBtn) {
      collapseBtn.addEventListener("click", () => {
        container.querySelectorAll("details.tb-topic-card").forEach((d) => { d.open = false; });
      });
    }
    container.querySelectorAll(".tb-toc-link").forEach((link) => {
      link.addEventListener("click", () => {
        const targetId = link.getAttribute("href")?.slice(1);
        if (!targetId) return;
        const target = document.getElementById(targetId);
        if (target && target.tagName === "DETAILS") target.open = true;
      });
    });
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
          ${block.heading ? `<h5 class="tb-block-heading">${formatInline(block.heading)}</h5>` : ""}
          <div class="tb-prose">${G.formatMarkdown(String(block.body || ""))}</div>
        </div>
      `;
    }

    if (type === "callout") {
      const tone = getCalloutTone(block.label);
      return `
        <aside class="tb-callout ${tone}">
          <div class="tb-callout-label">${G.escapeHtml(block.label || "Key Idea")}</div>
          <div class="tb-callout-body">${G.formatMarkdown(String(block.body || ""))}</div>
        </aside>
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
                ${rows
                  .map((r) => `<tr>${(Array.isArray(r) ? r : []).map((cell) => `<td>${formatInline(cell)}</td>`).join("")}</tr>`)
                  .join("")}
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
            <h5 class="tb-example-title">${formatInline(block.title || "Example")}</h5>
          </div>
          ${block.problem ? `<div class="tb-example-problem">${G.formatMarkdown(String(block.problem))}</div>` : ""}
          ${steps.length
            ? `
              <div class="tb-example-steps-label">Step-by-step walkthrough</div>
              <ol class="tb-example-steps">
                ${steps
                  .map(
                    (st, i) => `
                      <li class="tb-example-step">
                        <span class="tb-step-num">${i + 1}</span>
                        <div class="tb-step-text">${G.formatMarkdown(String(st))}</div>
                      </li>
                    `
                  )
                  .join("")}
              </ol>
            `
            : ""}
          ${block.answer
            ? `<div class="tb-example-answer"><span class="tb-answer-label">Answer</span><div class="tb-answer-text">${formatInline(block.answer)}</div></div>`
            : ""}
          ${block.takeaway
            ? `<div class="tb-example-takeaway"><strong>Why this matters:</strong> ${formatInline(block.takeaway)}</div>`
            : ""}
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
        const num = t.number ? `${t.number}. ` : `${i + 1}. `;
        return `<a class="tb-toc-link" href="#${G.escapeHtml(anchor)}">${G.escapeHtml(num + (t.title || "Topic"))}</a>`;
      })
      .join("");

    const topicCards = topics
      .map((t, i) => {
        const anchor = `topic-${String(t.topic_id || `t${i + 1}`).replace(/[^a-zA-Z0-9_-]/g, "")}`;
        const num = t.number || String(i + 1);
        const blocks = Array.isArray(t.blocks) ? t.blocks : [];
        return `
          <details class="tb-topic-card" id="${G.escapeHtml(anchor)}" open>
            <summary class="tb-topic-summary">
              <div class="tb-topic-summary-main">
                <span class="tb-topic-num">Topic ${G.escapeHtml(num)}</span>
                <h4 class="tb-topic-title">${formatInline(t.title || `Topic ${num}`)}</h4>
              </div>
              <div class="tb-topic-meta">
                ${t.difficulty ? `<span class="badge badge-mono">${G.escapeHtml(t.difficulty)}</span>` : ""}
                ${t.est_minutes ? `<span class="tb-topic-time">${G.escapeHtml(String(t.est_minutes))} min read</span>` : ""}
              </div>
            </summary>
            <div class="tb-topic-body">
              ${t.big_idea ? `<p class="tb-big-idea"><strong>The big idea:</strong> ${formatInline(t.big_idea)}</p>` : ""}
              ${t.pyq_focus ? `<div class="tb-pyq-focus"><span>Covers PYQ subtopics:</span> ${G.escapeHtml(t.pyq_focus)}</div>` : ""}
              <div class="tb-blocks">
                ${blocks.map(renderTextbookBlock).join("")}
              </div>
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
      .join("");

    return `
      <section id="sec-textbook" class="nb-section">
        <div class="nb-section-head">
          <div>
            <h3 class="nb-section-title">Textbook Study Guide (${topics.length} topic${topics.length === 1 ? "" : "s"})</h3>
            <span class="nb-section-hint">Plain-English explanations with worked examples &amp; self-check sums right in between</span>
          </div>
          <div class="tb-controls">
            <button type="button" class="btn btn-outline btn-sm" data-action="tb-expand-all">Expand All</button>
            <button type="button" class="btn btn-outline btn-sm" data-action="tb-collapse-all">Collapse All</button>
          </div>
        </div>
        <nav class="tb-toc" aria-label="Topics in this chapter">
          ${tocLinks}
        </nav>
        <div class="tb-topics-stack">
          ${topicCards}
        </div>
      </section>
    `;
  }

  function renderOrderChecklist(chapterId, items) {
    if (!items.length) return "";
    return `
      <section id="sec-order" class="nb-section">
        <div class="nb-section-head">
          <h3 class="nb-section-title">Must-Know Revision Order</h3>
          <span class="nb-section-hint">Tick items as you lock them in (saved locally)</span>
        </div>
        <ul class="order-checklist">
          ${items
            .map((item, i) => {
              const key = `${chapterId}::${i}`;
              const done = Boolean(state.checks[key]);
              return `
                <li class="order-check-item ${done ? "is-done" : ""}">
                  <label class="order-check-label">
                    <input type="checkbox" class="order-check-input" data-check-key="${G.escapeHtml(key)}" ${done ? "checked" : ""}>
                    <span class="order-check-text">${formatInline(item)}</span>
                  </label>
                </li>
              `;
            })
            .join("")}
        </ul>
      </section>
    `;
  }

  function renderVideosSection(videos) {
    if (!videos.length) return "";
    return `
      <section id="sec-videos" class="nb-section">
        <div class="nb-section-head">
          <h3 class="nb-section-title">Video Lectures (${videos.length})</h3>
          <span class="nb-section-hint">Topic-specific YouTube lectures (no playlists or promo videos) — opens in a new tab</span>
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

  function renderFormulasSection(formulas) {
    if (!formulas.length) return "";
    return `
      <section id="sec-formulas" class="nb-section">
        <div class="nb-section-head">
          <h3 class="nb-section-title">Formula Breakdown Cards (${formulas.length})</h3>
          <span class="nb-section-hint">Formula → every variable → twists → partial uses</span>
        </div>
        <div class="formula-stack">
          ${formulas
            .map((f, idx) => {
              const vars = Array.isArray(f.variables) ? f.variables : [];
              const twists = Array.isArray(f.twists) ? f.twists : [];
              const partials = Array.isArray(f.partial_uses) ? f.partial_uses : [];

              const varsHtml = vars.length
                ? `
                  <div>
                    <div class="formula-subhead">Variable Breakdown</div>
                    <div class="table-wrap">
                      <table class="var-table">
                        <thead>
                          <tr>
                            <th style="width: 110px;">Symbol</th>
                            <th>Meaning</th>
                            <th style="width: 34%;">Constraint / Unit</th>
                          </tr>
                        </thead>
                        <tbody>
                          ${vars
                            .map(
                              (v) => `
                                <tr>
                                  <td class="var-symbol-cell">${formatInline(v.symbol)}</td>
                                  <td>${formatInline(v.meaning)}</td>
                                  <td class="var-constraint-cell">${formatInline(v.constraint || "—")}</td>
                                </tr>
                              `
                            )
                            .join("")}
                        </tbody>
                      </table>
                    </div>
                  </div>
                `
                : "";

              const twistsHtml = twists.length
                ? `
                  <div>
                    <div class="formula-subhead">Formula Twists &amp; Sub-Formulas</div>
                    <div class="twists-grid">
                      ${twists
                        .map(
                          (tw) => `
                            <div class="twist-card">
                              <div class="twist-label">${formatInline(tw.label)}</div>
                              ${tw.derived_latex ? `<div class="twist-math">${G.escapeHtml(tw.derived_latex)}</div>` : ""}
                              ${tw.when_used ? `<div class="twist-when">${formatInline(tw.when_used)}</div>` : ""}
                            </div>
                          `
                        )
                        .join("")}
                    </div>
                  </div>
                `
                : "";

              const partialsHtml = partials.length
                ? `
                  <div class="partial-uses-box">
                    <div class="partial-uses-title">Partial-Formula Uses &amp; Shortcuts</div>
                    <ul class="partial-uses-list">
                      ${partials.map((p) => `<li>${formatInline(p)}</li>`).join("")}
                    </ul>
                  </div>
                `
                : "";

              return `
                <article class="formula-card">
                  <div class="formula-card-head">
                    <span class="formula-index">F${idx + 1}</span>
                    <h4 class="formula-name">${formatInline(f.name)}</h4>
                  </div>
                  ${f.latex ? `<div class="formula-display">${G.escapeHtml(f.latex)}</div>` : ""}
                  ${varsHtml}
                  ${twistsHtml}
                  ${partialsHtml}
                </article>
              `;
            })
            .join("")}
        </div>
      </section>
    `;
  }

  function renderNicheSection(nicheItems) {
    if (!nicheItems.length) return "";
    return `
      <section id="sec-niche" class="nb-section">
        <div class="nb-section-head">
          <h3 class="nb-section-title">Niche Sub-Topics &amp; Question Triggers (${nicheItems.length})</h3>
          <span class="nb-section-hint">Spot the phrasing → apply the exact rule</span>
        </div>
        <div class="niche-grid">
          ${nicheItems
            .map(
              (n) => `
                <article class="niche-card">
                  <h4 class="niche-title">${formatInline(n.title)}</h4>
                  ${n.trigger_in_question ? `<div class="niche-row"><span class="niche-tag">Trigger</span>${formatInline(n.trigger_in_question)}</div>` : ""}
                  ${n.exact_rule ? `<div class="niche-row"><span class="niche-tag">Rule</span>${formatInline(n.exact_rule)}</div>` : ""}
                  ${n.mini_example ? `<div class="niche-example"><span class="niche-tag">Mini Example</span>${formatInline(n.mini_example)}</div>` : ""}
                </article>
              `
            )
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
          <h3 class="nb-section-title">High-Retention Revision Points</h3>
          <span class="nb-section-hint">Short, scannable notebook cues</span>
        </div>
        <div class="handwritten-grid">
          ${sections
            .map((sec) => {
              const pts = Array.isArray(sec.points) ? sec.points : [];
              return `
                <article class="hw-group-card">
                  <h4 class="hw-group-heading">${formatInline(sec.heading || "Key Points")}</h4>
                  <ul class="hw-points-list">
                    ${pts.map((pt) => `<li class="hw-point-item">${formatInline(pt)}</li>`).join("")}
                  </ul>
                </article>
              `;
            })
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
          <h3 class="nb-section-title">Exam Traps: Mistake vs Reality (${traps.length})</h3>
          <span class="nb-section-hint">Run the quick check before locking your answer</span>
        </div>
        <div class="traps-stack">
          ${traps
            .map(
              (tr) => `
                <article class="trap-card">
                  <div class="trap-compare">
                    <div class="trap-col is-mistake">
                      <div class="trap-col-label">Common Mistake</div>
                      <div>${formatInline(tr.mistake)}</div>
                    </div>
                    <div class="trap-col is-reality">
                      <div class="trap-col-label">Reality</div>
                      <div>${formatInline(tr.reality)}</div>
                    </div>
                  </div>
                  ${tr.quick_check ? `<div class="trap-check"><strong>Quick Check:</strong> ${formatInline(tr.quick_check)}</div>` : ""}
                </article>
              `
            )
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
          <h3 class="nb-section-title">Quick Worked Examples (${examples.length})</h3>
          <span class="nb-section-hint">Concise step chips for rapid pattern recall</span>
        </div>
        <div class="examples-grid">
          ${examples
            .map((ex) => {
              const lines = Array.isArray(ex.solution_lines) ? ex.solution_lines : [];
              return `
                <article class="qe-card">
                  <h4 class="qe-title">${formatInline(ex.title)}</h4>
                  ${ex.problem ? `<div class="qe-problem">${formatInline(ex.problem)}</div>` : ""}
                  ${lines.length
                    ? `
                      <ol class="qe-steps">
                        ${lines
                          .map(
                            (line, i) => `
                              <li class="qe-step-chip">
                                <span class="qe-step-num">${i + 1}</span>
                                <span>${formatInline(line)}</span>
                              </li>
                            `
                          )
                          .join("")}
                      </ol>
                    `
                    : ""}
                </article>
              `;
            })
            .join("")}
        </div>
      </section>
    `;
  }

  function bindRefSheetsDrawer(chapterTitle) {
    const drawer = document.getElementById("refSheetsDrawer");
    const body = document.getElementById("refSheetsBody");
    if (!drawer || !body) return;

    drawer.addEventListener("toggle", async () => {
      if (!drawer.open || drawer.dataset.loaded === "true") return;
      const subId = drawer.dataset.subId;
      const chId = drawer.dataset.chId;

      body.innerHTML = `<div class="muted-text">Loading original reference sheet pages...</div>`;
      try {
        const notesData = await G.fetchOriginalNotes(subId);
        const chapters = Array.isArray(notesData.chapters) ? notesData.chapters : [];
        const matched = chapters.find((c) => c.chapter_id === chId);
        const pages = (Array.isArray(matched?.study_pages) ? matched.study_pages : []).filter(G.isSafeAssetUrl);

        if (!pages.length) {
          body.innerHTML = `<p class="muted-text">No scanned reference sheets are attached to this chapter.</p>`;
          drawer.dataset.loaded = "true";
          return;
        }

        const pdfLine = matched?.source_pdf
          ? `<p class="muted-text" style="margin-bottom: 0.75rem;">Source: <strong>${G.escapeHtml(matched.source_pdf)}</strong>${matched.source_page_range ? ` (Pages ${G.escapeHtml(Array.isArray(matched.source_page_range) ? matched.source_page_range.join("–") : matched.source_page_range)})` : ""}</p>`
          : "";

        body.innerHTML = `
          ${pdfLine}
          <div class="study-pages-grid">
            ${pages
              .map(
                (src, i) => `
                  <figure class="study-page-figure">
                    <figcaption class="study-page-figcaption">
                      <span>${G.escapeHtml(chapterTitle)} — Sheet ${i + 1} of ${pages.length}</span>
                      <span>Click image to zoom</span>
                    </figcaption>
                    <img
                      src="${G.encodeSafeUrl(src)}"
                      alt="${G.escapeHtml(chapterTitle)} reference sheet ${i + 1}"
                      loading="lazy"
                      decoding="async"
                      class="zoomable-img"
                      data-zoom-src="${G.encodeSafeUrl(src)}"
                      data-zoom-caption="${G.escapeHtml(`${chapterTitle} — Sheet ${i + 1}/${pages.length}`)}"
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
        body.innerHTML = `<p class="muted-text text-error">Could not load original reference sheets from /api/notes/${G.escapeHtml(subId)}.</p>`;
      }
    });
  }
})();
