/**
 * notes.js (v7.0)
 * VTU-Circle-inspired Subject & Module Index controller for notes.html.
 * - Without ?sub=... : Shows all 12 subjects grouped by Priority Tier (each with 6-7 modules).
 * - With    ?sub=... : Shows that subject's dedicated Module 1..6/7 index page, where each
 *                      module card opens its own separate page (module.html?sub=...&mod=...).
 * - Zero inline JS handlers, strict HTML escaping.
 */

"use strict";

(function () {
  const G = window.GATE;

  const state = {
    activeSubject: "",
    subjects: [],
    filterQuery: ""
  };

  function getTierBadgeClass(tierKey) {
    if (tierKey === "tier1") return "badge-tier1";
    if (tierKey === "high_yield") return "badge-high-yield";
    return "badge-tier2";
  }

  function formatReadTime(minutes) {
    const m = Math.max(0, Math.round(Number(minutes) || 0));
    if (m < 60) return `${m} min`;
    const h = Math.floor(m / 60);
    const rem = m % 60;
    return rem ? `${h}h ${rem}m` : `${h}h`;
  }

  document.addEventListener("DOMContentLoaded", () => {
    G.initSharedModals({ getActiveSubject: () => state.activeSubject });
    init();
  });

  async function init() {
    const params = new URLSearchParams(window.location.search);
    const subId = (params.get("sub") || "").trim();
    const highlightCh = (params.get("ch") || "").trim();
    const root = document.getElementById("notesIndexRoot");
    if (!root) return;

    try {
      if (subId) {
        state.activeSubject = subId;
        const data = await G.fetchNotesModules(subId);
        renderSubjectModuleIndex(root, data, highlightCh);
      } else {
        const data = await G.fetchNotesIndex();
        state.subjects = Array.isArray(data.subjects) ? data.subjects : [];
        renderAllSubjectsHub(root);
      }
    } catch (err) {
      console.error("Failed to load Notes Index:", err);
      root.innerHTML = `
        <div class="panel state-box state-box-error">
          Could not load the Notes Index from the backend API. Make sure the FastAPI server is running.
          <div class="state-actions">
            <a href="notes.html" class="btn btn-outline btn-sm">Back to All Subjects</a>
          </div>
        </div>
      `;
    }
  }

  function renderAllSubjectsHub(root) {
    const totalModules = state.subjects.reduce((acc, s) => acc + (s.module_count || 0), 0);
    const totalTopics = state.subjects.reduce((acc, s) => acc + (s.topic_count || 0), 0);
    const totalExamples = state.subjects.reduce((acc, s) => acc + (s.example_count || 0), 0);

    document.title = "Notes Index | GATE CS 2027";

    root.innerHTML = `
      <nav class="vc-breadcrumbs" aria-label="Breadcrumb">
        <a href="index.html" class="vc-crumb-pill">Dashboard</a>
        <span class="vc-crumb-sep" aria-hidden="true">&raquo;</span>
        <span class="vc-crumb-pill is-current">All Subjects Notes</span>
      </nav>

      <section class="panel vc-hero-panel">
        <div class="vc-hero-top">
          <div>
            <h1 class="page-title">Subject &amp; Module Notes Library</h1>
            <p class="page-subtitle">Pick any subject below to open its 6–7 indexed modules. Every module opens on its own clean, separate notes page with plain-English textbook lessons, worked examples, formulas, traps, and videos.</p>
          </div>
          <div class="vc-search-wrap">
            <label for="notesSubjectSearch" class="sr-only">Filter subjects</label>
            <input type="search" id="notesSubjectSearch" class="form-input vc-search-input" placeholder="Search subject (e.g. DBMS, Graphs, OS)..." />
          </div>
        </div>
        <div class="vc-meta-pills">
          <span class="vc-meta-pill"><strong>${state.subjects.length}</strong> Subjects</span>
          <span class="vc-meta-pill"><strong>${totalModules}</strong> Modules (6–7 / subject)</span>
          <span class="vc-meta-pill"><strong>${totalTopics}</strong> Textbook Lessons</span>
          <span class="vc-meta-pill"><strong>${totalExamples}</strong> Worked Examples</span>
        </div>
      </section>

      <div id="notesHubGroups" class="vc-tier-groups"></div>
    `;

    const searchInput = document.getElementById("notesSubjectSearch");
    if (searchInput) {
      searchInput.addEventListener("input", () => {
        state.filterQuery = searchInput.value.trim().toLowerCase();
        renderSubjectGroups();
      });
    }

    renderSubjectGroups();
  }

  function renderSubjectGroups() {
    const container = document.getElementById("notesHubGroups");
    if (!container) return;

    const q = state.filterQuery;
    const filtered = q
      ? state.subjects.filter(
          (s) =>
            String(s.name || "").toLowerCase().includes(q) ||
            String(s.code || "").toLowerCase().includes(q) ||
            String(s.id || "").toLowerCase().includes(q)
        )
      : state.subjects;

    if (!filtered.length) {
      container.innerHTML = `<div class="panel state-box">No subjects match "${G.escapeHtml(q)}".</div>`;
      return;
    }

    const tierGroups = [
      { key: "tier1", title: "Tier 1 — Top Priority Scoring Subjects", cls: "tier-bar-1" },
      { key: "tier2", title: "Tier 2 — Core CS & Engineering Mathematics", cls: "tier-bar-2" },
      { key: "high_yield", title: "High-Yield Focus Subjects", cls: "tier-bar-3" }
    ];

    container.innerHTML = tierGroups
      .map((tg) => {
        const items = filtered.filter((s) => (s.tier || "tier2") === tg.key);
        if (!items.length) return "";
        return `
          <section class="vc-tier-section">
            <div class="vc-section-banner ${tg.cls}">
              <h2 class="vc-section-banner-title">${G.escapeHtml(tg.title)}</h2>
              <span class="vc-section-banner-count">${items.length} subject${items.length === 1 ? "" : "s"}</span>
            </div>
            <div class="vc-subject-grid">
              ${items
                .map((s) => {
                  const subUrl = `notes.html?sub=${encodeURIComponent(s.id)}`;
                  return `
                    <article class="vc-subject-card">
                      <a href="${subUrl}" class="vc-subject-thumb">
                        <span class="vc-thumb-code">${G.escapeHtml(s.code || s.id.toUpperCase())}</span>
                        <span class="vc-thumb-modules">${G.escapeHtml(String(s.module_count))} Modules</span>
                      </a>
                      <div class="vc-subject-body">
                        <div class="vc-subject-head">
                          <span class="badge ${getTierBadgeClass(s.tier)}">${G.escapeHtml(s.weightage || "GATE CS")}</span>
                          <span class="vc-read-chip">${G.escapeHtml(formatReadTime(s.est_minutes))}</span>
                        </div>
                        <h3 class="vc-subject-name">
                          <a href="${subUrl}">${G.escapeHtml(s.name)}</a>
                        </h3>
                        <div class="vc-subject-stats">
                          <span>${s.topic_count} lessons</span>
                          <span>&middot;</span>
                          <span>${s.example_count} examples</span>
                          <span>&middot;</span>
                          <span>${s.formula_count} formulas</span>
                          <span>&middot;</span>
                          <span>${s.video_count} videos</span>
                        </div>
                        <div class="vc-subject-actions">
                          <a href="${subUrl}" class="btn btn-primary vc-btn-full">View ${s.module_count} Modules &rarr;</a>
                          <div class="vc-subject-sublinks">
                            <a href="pyqs.html?sub=${encodeURIComponent(s.id)}">PYQs (${s.pyq_count})</a>
                            <a href="workout.html?sub=${encodeURIComponent(s.id)}">Practice (${s.practice_count})</a>
                          </div>
                        </div>
                      </div>
                    </article>
                  `;
                })
                .join("")}
            </div>
          </section>
        `;
      })
      .join("");
  }

  function renderSubjectModuleIndex(root, data, highlightCh) {
    const subId = data.subject_id || state.activeSubject;
    const mods = Array.isArray(data.modules) ? data.modules : [];
    const tierKey = data.tier || "tier2";
    document.title = `${data.subject_name || subId} — ${mods.length} Modules | GATE CS 2027`;

    const metaPills = [
      data.code ? `<span class="vc-meta-pill is-accent">Code: <strong>${G.escapeHtml(data.code)}</strong></span>` : "",
      `<span class="vc-meta-pill">Weightage: <strong>${G.escapeHtml(data.weightage || "GATE CS")}</strong></span>`,
      `<span class="vc-meta-pill">Modules: <strong>${mods.length}</strong></span>`,
      `<span class="vc-meta-pill">Lessons: <strong>${data.total_topics || 0}</strong></span>`,
      `<span class="vc-meta-pill">Worked Examples: <strong>${data.total_examples || 0}</strong></span>`,
      `<span class="vc-meta-pill">Formulas: <strong>${data.total_formulas || 0}</strong></span>`,
      `<span class="vc-meta-pill">Videos: <strong>${data.total_videos || 0}</strong></span>`,
      `<span class="vc-meta-pill">Est. Study: <strong>${G.escapeHtml(formatReadTime(data.est_minutes))}</strong></span>`
    ].filter(Boolean).join("");

    const modCardsHtml = mods
      .map((m) => {
        const c = m.counts || {};
        const modUrl = `module.html?sub=${encodeURIComponent(subId)}&mod=${encodeURIComponent(m.module_id)}`;
        const firstCh = Array.isArray(m.source_chapter_ids) && m.source_chapter_ids.length ? m.source_chapter_ids[0] : "";
        const pyqUrl = firstCh
          ? `pyqs.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(firstCh)}`
          : `pyqs.html?sub=${encodeURIComponent(subId)}`;
        const drillUrl = firstCh
          ? `workout.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(firstCh)}`
          : `workout.html?sub=${encodeURIComponent(subId)}`;
        const isHighlighted = highlightCh && Array.isArray(m.source_chapter_ids) && m.source_chapter_ids.includes(highlightCh);
        const syllabusList = Array.isArray(m.syllabus_items) ? m.syllabus_items : [];

        return `
          <article class="vc-module-card ${isHighlighted ? "is-highlighted" : ""}">
            <div class="vc-module-badge-row">
              <span class="vc-module-badge">MODULE ${G.escapeHtml(String(m.number))}</span>
              <span class="vc-read-chip">${G.escapeHtml(formatReadTime(m.est_minutes))} read</span>
            </div>
            <h3 class="vc-module-title">${G.escapeHtml(m.title)}</h3>
            ${m.summary ? `<p class="vc-module-summary">${G.escapeHtml(m.summary)}</p>` : ""}
            ${syllabusList.length
              ? `
                <ul class="vc-module-syllabus">
                  ${syllabusList.map((item) => `<li>${G.escapeHtml(item)}</li>`).join("")}
                </ul>
              `
              : ""}
            <div class="vc-module-counts">
              <span>${c.topics || 0} lesson${c.topics === 1 ? "" : "s"}</span>
              <span>${c.examples || 0} worked example${c.examples === 1 ? "" : "s"}</span>
              <span>${c.formulas || 0} formula${c.formulas === 1 ? "" : "s"}</span>
              <span>${c.traps || 0} trap${c.traps === 1 ? "" : "s"}</span>
              ${c.videos ? `<span>${c.videos} video${c.videos === 1 ? "" : "s"}</span>` : ""}
            </div>
            <div class="vc-module-actions">
              <a href="${modUrl}" class="btn btn-primary vc-btn-module">Open Module ${G.escapeHtml(String(m.number))} Notes &rarr;</a>
              <div class="vc-module-extras">
                <a href="${pyqUrl}" class="vc-text-link">Matching PYQs</a>
                <a href="${drillUrl}" class="vc-text-link">Practice Drills</a>
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    const prevSub = data.prev_subject;
    const nextSub = data.next_subject;

    root.innerHTML = `
      <nav class="vc-breadcrumbs" aria-label="Breadcrumb">
        <a href="index.html" class="vc-crumb-pill">Dashboard</a>
        <span class="vc-crumb-sep" aria-hidden="true">&raquo;</span>
        <a href="notes.html" class="vc-crumb-pill">All Subjects</a>
        <span class="vc-crumb-sep" aria-hidden="true">&raquo;</span>
        <span class="vc-crumb-pill is-current">${G.escapeHtml(data.subject_name || subId)}</span>
      </nav>

      <section class="panel vc-subject-header-panel">
        <div class="vc-subject-header-top">
          <div>
            <span class="badge ${getTierBadgeClass(tierKey)}">${G.escapeHtml(data.priority_label || "GATE CS")}</span>
            <h1 class="page-title vc-subject-page-title">${G.escapeHtml(data.subject_name || subId)}</h1>
            <p class="page-subtitle">Structured into <strong>${mods.length} focused modules</strong>. Select any module to open its dedicated notes page with textbook lessons, worked examples, formulas, traps, and video lectures.</p>
          </div>
          <div class="vc-subject-header-btns">
            <a href="notes.html" class="btn btn-outline btn-sm">&larr; All Subjects</a>
            <button type="button" class="btn btn-outline btn-sm" id="subjectIndexAskAiBtn">Ask Gemini AI</button>
          </div>
        </div>
        <div class="vc-meta-pills">${metaPills}</div>
      </section>

      <div class="vc-section-banner">
        <h2 class="vc-section-banner-title">STUDY MODULES (1 – ${mods.length})</h2>
        <span class="vc-section-banner-count">Each module opens on its own page</span>
      </div>

      <section class="vc-modules-grid" aria-label="Modules">
        ${modCardsHtml}
      </section>

      <section class="vc-papers-banner">
        <div>
          <div class="vc-papers-eyebrow">Question Bank &amp; Revision</div>
          <h2 class="vc-papers-title">Previous Year Questions, Practice Drills &amp; Mock Tests</h2>
          <p class="vc-papers-text">After reading a module, lock it in with real GATE PYQs (${data.pyq_count || 0}) and solver-verified practice questions (${data.practice_count || 0}).</p>
        </div>
        <div class="vc-papers-actions">
          <a href="pyqs.html?sub=${encodeURIComponent(subId)}" class="btn btn-primary">View Subject PYQs &rarr;</a>
          <a href="workout.html?sub=${encodeURIComponent(subId)}" class="btn btn-secondary">Practice Drills</a>
          <a href="mocks.html" class="btn btn-outline">10-Test Mocks</a>
        </div>
      </section>

      <nav class="vc-sibling-nav" aria-label="Previous and next subject">
        ${prevSub
          ? `<a href="notes.html?sub=${encodeURIComponent(prevSub.id)}" class="vc-sibling-link">&larr; <span><small>Previous Subject</small><strong>${G.escapeHtml(prevSub.name)}</strong></span></a>`
          : `<span></span>`}
        ${nextSub
          ? `<a href="notes.html?sub=${encodeURIComponent(nextSub.id)}" class="vc-sibling-link is-next"><span><small>Next Subject</small><strong>${G.escapeHtml(nextSub.name)}</strong></span> &rarr;</a>`
          : `<span></span>`}
      </nav>
    `;

    const askBtn = document.getElementById("subjectIndexAskAiBtn");
    if (askBtn) {
      askBtn.addEventListener("click", () => {
        G.openAITutorForChapter(subId, data.subject_name || subId, null);
      });
    }
  }
})();
