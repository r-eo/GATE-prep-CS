/**
 * app.js
 * Controllers for:
 * - Dashboard (index.html): priority-grouped Tier 1 / Tier 2 / Tier 3 cards,
 *   separate PYQ & Practice counts, mock series progress strip, chapter drawers
 * - Chapter PYQs (pyqs.html): strictly source=pyq (official 1987–2026 GATE PYQs)
 * - Practice Drills (workout.html): strictly source=practice (solver-verified drills)
 *
 * Depends on shared.js (window.GATE). Zero inline JS handlers.
 */

"use strict";

(function () {
  const G = window.GATE;

  const state = {
    subjects: [],
    progress: {},
    source: "pyq", // "pyq" | "practice"
    currentSubject: "",
    currentFiltersData: null,
    subjectQuestions: [],
    filteredQuestions: [],
    pendingMSQ: {},
    filter: {
      chapter_id: "",
      subtopic: "",
      q_type: "",
      difficulty: "",
      year: "",
      status: "",
      search: "",
      page: 1,
      pageSize: 25
    }
  };

  let searchDebounceTimer = null;

  document.addEventListener("DOMContentLoaded", () => {
    state.progress = G.loadProgress();
    G.initSharedModals({ getActiveSubject: () => state.currentSubject });

    const page = document.body.dataset.page;
    if (page === "dashboard") {
      initDashboard();
    } else if (page === "pyqs") {
      state.source = "pyq";
      initPracticeWorkspace();
    } else if (page === "workout") {
      state.source = "practice";
      initPracticeWorkspace();
    }
  });

  function getProgressEntry(qId) {
    const entry = state.progress[qId];
    return entry && typeof entry === "object" ? entry : null;
  }

  function setProgressEntry(q, patch) {
    const existing = getProgressEntry(q.id) || {};
    const next = {
      answer: existing.answer ?? null,
      status: existing.status ?? null,
      bookmarked: Boolean(existing.bookmarked),
      subject_id: q.subject_id || state.currentSubject || existing.subject_id || "",
      chapter_id: q.chapter_id || existing.chapter_id || "",
      source: existing.source || state.source || "pyq",
      ...patch
    };

    if (
      !next.status &&
      !next.bookmarked &&
      (next.answer === null || next.answer === undefined || next.answer === "")
    ) {
      delete state.progress[q.id];
    } else {
      state.progress[q.id] = next;
    }
    G.saveProgress(state.progress);
    return next;
  }

  function sortSubjectsByPriority(subjects) {
    return subjects.slice().sort((a, b) => G.getSubjectSortRank(a.id) - G.getSubjectSortRank(b.id));
  }

  function populateTieredSubjectSelect(selectEl, subjects, selectedId) {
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

  /* ========================================================================
     1. DASHBOARD (index.html)
     ======================================================================== */
  async function initDashboard() {
    const container = document.getElementById("tiersContainer");
    if (!container) return;

    renderMockSeriesStrip();

    try {
      const data = await G.fetchSubjects();
      state.subjects = sortSubjectsByPriority(Array.isArray(data.subjects) ? data.subjects : []);
      renderDashboardSummary(data);
      renderDashboardTiers(state.subjects);
      bindDashboardEvents();
    } catch (err) {
      console.error("Error loading subjects:", err);
      container.innerHTML = `<div class="panel state-box state-box-error">Failed to load curriculum from backend API. Make sure the FastAPI server is running.</div>`;
    }
  }

  function renderMockSeriesStrip() {
    const el = document.getElementById("mockSeriesStat");
    if (!el) return;
    const history = G.loadMockHistory();
    const completedIds = Object.keys(history).filter((id) => Number(history[id]?.attempt_count) > 0);
    const bestVals = completedIds
      .map((id) => Number(history[id]?.best_score))
      .filter((n) => Number.isFinite(n));
    const bestSuffix = bestVals.length ? ` · Best: ${Math.max(...bestVals).toFixed(1)}/100` : "";
    el.textContent = `${completedIds.length} / 10 completed${bestSuffix}`;
  }

  function renderDashboardSummary(data) {
    const subjects = state.subjects;
    const totalSubjects = Number(data.total_subjects) || subjects.length;
    const totalPyqs =
      Number(data.total_pyqs) ||
      subjects.reduce((sum, s) => sum + (Number(s.pyq_count ?? s.question_count) || 0), 0);
    const totalPractice =
      Number(data.total_practice) ||
      subjects.reduce((sum, s) => sum + (Number(s.practice_count) || 0), 0);
    const totalAll = totalPyqs + totalPractice;

    const stats = G.summarizeEntries(Object.values(state.progress));

    const setText = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.textContent = String(val);
    };

    setText("statSubjects", totalSubjects);
    setText("statPyqs", totalPyqs.toLocaleString());
    setText("statPractice", totalPractice.toLocaleString());
    setText("statAttempted", stats.attempted.toLocaleString());
    setText("statAccuracy", stats.accuracy);
    setText("statBookmarked", stats.bookmarked.toLocaleString());

    const pct = (n) => (totalAll > 0 ? Math.min(100, (n / totalAll) * 100).toFixed(2) : "0");
    const barCorrect = document.getElementById("overallBarCorrect");
    const barWrong = document.getElementById("overallBarWrong");
    const barReviewed = document.getElementById("overallBarReviewed");
    if (barCorrect) barCorrect.style.width = `${pct(stats.correct)}%`;
    if (barWrong) barWrong.style.width = `${pct(stats.wrong)}%`;
    if (barReviewed) barReviewed.style.width = `${pct(stats.reviewed)}%`;

    const completionPct = totalAll > 0 ? ((stats.attempted / totalAll) * 100).toFixed(1) : "0.0";
    setText(
      "overallProgressText",
      `${stats.attempted.toLocaleString()} / ${totalAll.toLocaleString()} total attempted (${completionPct}%) · Correct: ${stats.correct} · Wrong: ${stats.wrong} · Reviewed: ${stats.reviewed} · Saved: ${stats.bookmarked}`
    );
  }

  function renderDashboardTiers(subjects) {
    const container = document.getElementById("tiersContainer");
    if (!container) return;

    const grouped = new Map(G.TIER_DEFS.map((t) => [t.key, { meta: t, items: [] }]));
    subjects.forEach((s) => {
      const key = G.getTierKey(s);
      if (!grouped.has(key)) grouped.set(key, { meta: G.getTierMeta(key), items: [] });
      grouped.get(key).items.push(s);
    });

    const sections = Array.from(grouped.values()).filter((g) => g.items.length > 0);
    if (!sections.length) {
      container.innerHTML = `<div class="panel state-box">No subjects found in the curriculum database.</div>`;
      return;
    }

    container.innerHTML = sections
      .map(({ meta, items }) => {
        const tierPyqs = items.reduce((sum, s) => sum + (Number(s.pyq_count ?? s.question_count) || 0), 0);
        const tierPractice = items.reduce((sum, s) => sum + (Number(s.practice_count) || 0), 0);
        const metaParts = [
          `${items.length} subjects`,
          `${tierPyqs.toLocaleString()} PYQs`,
          `${tierPractice.toLocaleString()} Practice`
        ];

        return `
          <section class="tier-section" aria-label="${G.escapeHtml(meta.label)}">
            <div class="tier-header is-${G.escapeHtml(meta.key)}">
              <div class="tier-title-wrap">
                <h2 class="tier-title">${G.escapeHtml(meta.label)}</h2>
                <span class="tier-subtitle">${G.escapeHtml(meta.subtitle)}</span>
              </div>
              <span class="tier-meta">${G.escapeHtml(metaParts.join(" · "))}</span>
            </div>
            <div class="subject-grid">
              ${items.map(renderSubjectCard).join("")}
            </div>
          </section>
        `;
      })
      .join("");
  }

  function renderSubjectCard(s) {
    const pyqCount = Number(s.pyq_count ?? s.question_count) || 0;
    const practiceCount = Number(s.practice_count) || 0;
    const totalQs = pyqCount + practiceCount;
    const chCount = Number(s.chapter_count) || 0;
    const tierKey = G.getTierKey(s);
    const isHighYield = tierKey === "high_yield";

    const subEntries = Object.values(state.progress).filter((e) => e && e.subject_id === s.id);
    const stats = G.summarizeEntries(subEntries);

    const pct = (n) => (totalQs > 0 ? Math.min(100, (n / totalQs) * 100).toFixed(2) : "0");
    const code = s.code || s.id.toUpperCase().slice(0, 6);
    const notesUrl = `notes.html?sub=${encodeURIComponent(s.id)}`;
    const pyqsUrl = `pyqs.html?sub=${encodeURIComponent(s.id)}`;
    const practiceUrl = `workout.html?sub=${encodeURIComponent(s.id)}`;

    return `
      <article class="subject-card is-${G.escapeHtml(tierKey)}" data-subject-id="${G.escapeHtml(s.id)}">
        <div class="subject-card-head">
          <div class="subject-card-title-row">
            <span class="subject-code">${G.escapeHtml(code)}</span>
            <h3 class="subject-name">${G.escapeHtml(s.name)}</h3>
          </div>
          ${s.weightage ? `<span class="subject-weight">${G.escapeHtml(s.weightage)}</span>` : ""}
        </div>

        ${isHighYield ? `<div class="subject-focus-note">Focus: PYQs + Top 5 Patterns</div>` : ""}

        <div class="subject-counts-row">
          <span class="count-pill is-pyq">PYQs: ${pyqCount.toLocaleString()}</span>
          <span class="count-pill is-practice">Practice: ${practiceCount.toLocaleString()}</span>
          <span class="muted-text">· ${chCount} ch</span>
        </div>

        <div class="subject-mastery">
          <div class="progress-track" aria-label="${G.escapeHtml(s.name)} mastery progress">
            <div class="progress-fill-correct" style="width: ${pct(stats.correct)}%"></div>
            <div class="progress-fill-wrong" style="width: ${pct(stats.wrong)}%"></div>
            <div class="progress-fill-reviewed" style="width: ${pct(stats.reviewed)}%"></div>
          </div>
          <div class="subject-mastery-meta">
            <span>${stats.attempted.toLocaleString()} / ${totalQs.toLocaleString()} attempted</span>
            <span>Acc: ${stats.accuracy}${stats.bookmarked ? ` · ${stats.bookmarked} saved` : ""}</span>
          </div>
        </div>

        <div class="subject-actions">
          <a href="${notesUrl}" class="btn btn-secondary btn-sm">Notes</a>
          <a href="${pyqsUrl}" class="btn btn-primary btn-sm">PYQs</a>
          <a href="${practiceUrl}" class="btn btn-outline btn-sm">Practice</a>
          <button type="button" class="btn btn-outline btn-sm btn-expand" data-action="toggle-chapters" data-sub-id="${G.escapeHtml(s.id)}" aria-expanded="false">
            Chapters (${chCount})
          </button>
        </div>

        <div class="chapter-drawer" id="drawer-${G.escapeHtml(s.id)}" hidden></div>
      </article>
    `;
  }

  function bindDashboardEvents() {
    const container = document.getElementById("tiersContainer");
    if (!container) return;

    container.addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-action='toggle-chapters']");
      if (!btn) return;
      const subId = btn.dataset.subId;
      const drawer = document.getElementById(`drawer-${subId}`);
      if (!drawer || !subId) return;

      const isExpanded = btn.getAttribute("aria-expanded") === "true";
      if (isExpanded) {
        drawer.hidden = true;
        btn.setAttribute("aria-expanded", "false");
        btn.textContent = btn.textContent.replace("▾", "▸");
        return;
      }

      drawer.hidden = false;
      btn.setAttribute("aria-expanded", "true");
      btn.textContent = btn.textContent.replace("▸", "▾");
      if (drawer.dataset.loaded === "true") return;

      drawer.innerHTML = `<div class="muted-text">Loading chapters...</div>`;
      try {
        const filters = await G.fetchFilters(subId, "pyq");
        const chapters = Array.isArray(filters.chapters) ? filters.chapters : [];
        if (!chapters.length) {
          drawer.innerHTML = `<div class="muted-text">No chapters listed.</div>`;
          drawer.dataset.loaded = "true";
          return;
        }

        drawer.innerHTML = `
          <div class="chapter-mini-list">
            ${chapters
              .map((ch, idx) => {
                const chEntries = Object.values(state.progress).filter(
                  (entry) =>
                    entry &&
                    entry.subject_id === subId &&
                    entry.chapter_id === ch.chapter_id &&
                    (!entry.source || entry.source === "pyq")
                );
                const chStats = G.summarizeEntries(chEntries);
                const chNotesUrl = `notes.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(ch.chapter_id)}`;
                const chPyqsUrl = `pyqs.html?sub=${encodeURIComponent(subId)}&ch=${encodeURIComponent(ch.chapter_id)}`;
                return `
                  <div class="chapter-mini-row">
                    <div class="chapter-mini-info">
                      <span class="chapter-mini-title">${idx + 1}. ${G.escapeHtml(ch.title)}</span>
                      <span class="chapter-mini-meta">${chStats.attempted}/${Number(ch.count) || 0} PYQs done · Acc: ${chStats.accuracy}</span>
                    </div>
                    <div class="chapter-mini-links">
                      <a href="${chNotesUrl}" class="btn btn-secondary btn-xs">Notes</a>
                      <a href="${chPyqsUrl}" class="btn btn-primary btn-xs">PYQs</a>
                    </div>
                  </div>
                `;
              })
              .join("")}
          </div>
        `;
        drawer.dataset.loaded = "true";
      } catch (err) {
        console.error("Failed to load chapter filters:", err);
        drawer.innerHTML = `<div class="muted-text text-error">Failed to load chapters.</div>`;
      }
    });
  }

  /* ========================================================================
     2. SHARED QUESTION WORKSPACE (pyqs.html & workout.html)
     ======================================================================== */
  async function initPracticeWorkspace() {
    const params = new URLSearchParams(window.location.search);
    let subId = params.get("sub") || "";
    const parsedLimit = parseInt(params.get("limit") || "25", 10);

    state.filter = {
      chapter_id: params.get("ch") || "",
      subtopic: params.get("subtopic") || "",
      q_type: params.get("q_type") || "",
      difficulty: params.get("difficulty") || "",
      year: params.get("year") || "",
      status: params.get("status") || "",
      search: params.get("search") || "",
      page: Math.max(1, parseInt(params.get("page") || "1", 10) || 1),
      pageSize: [15, 25, 50, 100].includes(parsedLimit) ? parsedLimit : 25
    };

    bindWorkspaceControls();

    try {
      const data = await G.fetchSubjects();
      state.subjects = sortSubjectsByPriority(Array.isArray(data.subjects) ? data.subjects : []);
      if (!subId && state.subjects.length) {
        subId = state.subjects[0].id;
      }

      populateTieredSubjectSelect(document.getElementById("workoutSubjectSelect"), state.subjects, subId);
      syncFilterInputsFromState();

      if (subId) {
        await loadWorkspaceSubject(subId);
      } else {
        const qList = document.getElementById("questionsList");
        if (qList) qList.innerHTML = `<div class="panel state-box">No subjects available.</div>`;
      }
    } catch (err) {
      console.error("Error initializing workspace:", err);
      const qList = document.getElementById("questionsList");
      if (qList) {
        qList.innerHTML = `<div class="panel state-box state-box-error">Failed to load questions from backend API. Make sure the FastAPI server is running.</div>`;
      }
    }
  }

  function bindWorkspaceControls() {
    const toggleBtn = document.getElementById("toggleSidebarBtn");
    const sidebar = document.getElementById("workoutSidebar");
    if (toggleBtn && sidebar) {
      toggleBtn.addEventListener("click", () => {
        const open = sidebar.classList.toggle("is-open");
        toggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
      });
    }

    const subSelect = document.getElementById("workoutSubjectSelect");
    if (subSelect) {
      subSelect.addEventListener("change", async () => {
        const nextSub = subSelect.value;
        if (!nextSub) return;
        state.filter.chapter_id = "";
        state.filter.subtopic = "";
        state.filter.year = "";
        state.filter.page = 1;
        syncFilterInputsFromState();
        syncWorkspaceUrl();
        await loadWorkspaceSubject(nextSub);
      });
    }

    const bindSelect = (id, key) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener("change", () => {
        state.filter[key] = key === "pageSize" ? Number(el.value) || 25 : el.value;
        state.filter.page = 1;
        applyFiltersAndRender();
      });
    };

    bindSelect("filterType", "q_type");
    bindSelect("filterDifficulty", "difficulty");
    bindSelect("filterYear", "year");
    bindSelect("filterStatus", "status");
    bindSelect("filterPageSize", "pageSize");

    const searchInput = document.getElementById("filterSearch");
    if (searchInput) {
      searchInput.addEventListener("input", () => {
        clearTimeout(searchDebounceTimer);
        searchDebounceTimer = setTimeout(() => {
          state.filter.search = searchInput.value.trim();
          state.filter.page = 1;
          applyFiltersAndRender();
        }, 200);
      });
    }

    const clearBtn = document.getElementById("clearFiltersBtn");
    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        state.filter.q_type = "";
        state.filter.difficulty = "";
        state.filter.year = "";
        state.filter.status = "";
        state.filter.search = "";
        state.filter.page = 1;
        syncFilterInputsFromState();
        applyFiltersAndRender();
      });
    }

    const resetBtn = document.getElementById("resetChapterBtn");
    if (resetBtn) resetBtn.addEventListener("click", handleResetProgress);

    const evalBtn = document.getElementById("evaluateQuizBtn");
    if (evalBtn) evalBtn.addEventListener("click", submitEvaluation);

    const sidebarTree = document.getElementById("sidebarTree");
    if (sidebarTree) {
      sidebarTree.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-nav-scope]");
        if (!btn) return;
        state.filter.chapter_id = btn.dataset.chId || "";
        state.filter.subtopic = btn.dataset.subtopic || "";
        state.filter.page = 1;
        applyFiltersAndRender();
        if (sidebar && window.innerWidth <= 960) {
          sidebar.classList.remove("is-open");
          if (toggleBtn) toggleBtn.setAttribute("aria-expanded", "false");
        }
      });
    }

    ["paginationTop", "paginationBottom"].forEach((id) => {
      const bar = document.getElementById(id);
      if (!bar) return;
      bar.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-page]");
        if (!btn || btn.disabled) return;
        state.filter.page = Number(btn.dataset.page) || 1;
        applyFiltersAndRender();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    const qList = document.getElementById("questionsList");
    if (qList) {
      qList.addEventListener("click", handleQuestionListClick);
      qList.addEventListener("keydown", handleQuestionListKeydown);
    }
  }

  function syncFilterInputsFromState() {
    const f = state.filter;
    const setVal = (id, v) => {
      const el = document.getElementById(id);
      if (el) el.value = String(v ?? "");
    };
    setVal("filterType", f.q_type);
    setVal("filterDifficulty", f.difficulty);
    setVal("filterYear", f.year);
    setVal("filterStatus", f.status);
    setVal("filterSearch", f.search);
    setVal("filterPageSize", f.pageSize);
  }

  function syncWorkspaceUrl() {
    const f = state.filter;
    G.updateUrlParams({
      sub: state.currentSubject,
      ch: f.chapter_id,
      subtopic: f.subtopic,
      q_type: f.q_type,
      difficulty: f.difficulty,
      year: f.year,
      status: f.status,
      search: f.search,
      page: f.page,
      limit: f.pageSize
    });
  }

  function updateCrossLinks() {
    const sub = encodeURIComponent(state.currentSubject);
    const chQuery = state.filter.chapter_id ? `&ch=${encodeURIComponent(state.filter.chapter_id)}` : "";
    const stQuery = state.filter.subtopic ? `&subtopic=${encodeURIComponent(state.filter.subtopic)}` : "";

    const notesLink = document.getElementById("sidebarNotesLink");
    if (notesLink) notesLink.href = `notes.html?sub=${sub}${chQuery}`;

    const altLink = document.getElementById("sidebarAltSourceLink");
    if (altLink) {
      altLink.href = state.source === "pyq"
        ? `workout.html?sub=${sub}${chQuery}${stQuery}`
        : `pyqs.html?sub=${sub}${chQuery}${stQuery}`;
    }

    const switchPyqs = document.getElementById("switchPyqsLink");
    const switchPractice = document.getElementById("switchPracticeLink");
    if (switchPyqs) switchPyqs.href = `pyqs.html?sub=${sub}${chQuery}${stQuery}`;
    if (switchPractice) switchPractice.href = `workout.html?sub=${sub}${chQuery}${stQuery}`;
  }

  async function loadWorkspaceSubject(subId) {
    state.currentSubject = subId;
    state.pendingMSQ = {};

    const qList = document.getElementById("questionsList");
    if (qList) {
      qList.innerHTML = `<div class="panel state-box">Loading ${state.source === "pyq" ? "official GATE PYQs" : "practice drills"}...</div>`;
    }

    const [filtersData, questions] = await Promise.all([
      G.fetchFilters(subId, state.source),
      G.fetchAllSubjectQuestions(subId, state.source)
    ]);

    state.currentFiltersData = filtersData;
    state.subjectQuestions = questions;

    // Year filter only meaningful when items actually carry years (PYQs)
    const yearWrap = document.getElementById("filterYearWrap");
    const yearSelect = document.getElementById("filterYear");
    const yearsSet = new Set();
    if (Array.isArray(filtersData.years)) {
      filtersData.years.forEach((y) => {
        if (y !== null && y !== undefined && String(y).trim() !== "") yearsSet.add(String(y));
      });
    }
    questions.forEach((q) => {
      if (q.year !== null && q.year !== undefined && String(q.year).trim() !== "") yearsSet.add(String(q.year));
    });
    const sortedYears = Array.from(yearsSet).sort((a, b) => Number(b) - Number(a) || b.localeCompare(a));

    if (yearWrap) yearWrap.hidden = state.source === "practice" && sortedYears.length === 0;
    if (yearSelect) {
      yearSelect.innerHTML =
        `<option value="">All Years</option>` +
        sortedYears.map((y) => `<option value="${G.escapeHtml(y)}">${G.escapeHtml(y)}</option>`).join("");
      yearSelect.value = sortedYears.includes(state.filter.year) ? state.filter.year : "";
      if (!sortedYears.includes(state.filter.year)) state.filter.year = "";
    }

    const subSelect = document.getElementById("workoutSubjectSelect");
    if (subSelect) subSelect.value = subId;

    applyFiltersAndRender();
  }

  function getScopeQuestions() {
    const f = state.filter;
    const subtopicNorm = f.subtopic.trim().toLowerCase();
    return state.subjectQuestions.filter((q) => {
      if (f.chapter_id && q.chapter_id !== f.chapter_id) return false;
      if (subtopicNorm) {
        const qSub = String(q.subtopic || "").trim().toLowerCase();
        const qCode = String(q.subtopic_code || "").trim().toLowerCase();
        if (qSub !== subtopicNorm && qCode !== subtopicNorm) return false;
      }
      return true;
    });
  }

  function filterQuestions(scopeQuestions) {
    const f = state.filter;
    const searchNorm = f.search.trim().toLowerCase();

    return scopeQuestions.filter((q) => {
      if (f.q_type && String(q.type || "").toUpperCase() !== f.q_type.toUpperCase()) return false;
      if (f.difficulty && String(q.difficulty || "").toLowerCase() !== f.difficulty.toLowerCase()) return false;
      if (f.year && String(q.year ?? "") !== String(f.year)) return false;

      if (f.status) {
        const entry = getProgressEntry(q.id);
        if (f.status === "unattempted" && entry && G.isAttemptStatus(entry.status)) return false;
        if (f.status === "correct" && entry?.status !== "correct") return false;
        if (f.status === "wrong" && entry?.status !== "wrong") return false;
        if (f.status === "reviewed" && entry?.status !== "reviewed") return false;
        if (f.status === "bookmarked" && !entry?.bookmarked) return false;
      }

      if (searchNorm) {
        const haystack = [
          q.id,
          q.ref_code,
          q.header,
          q.chapter,
          q.subtopic,
          q.subtopic_code,
          q.year,
          q.question,
          Array.isArray(q.tags) ? q.tags.join(" ") : ""
        ]
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(searchNorm)) return false;
      }

      return true;
    });
  }

  function applyFiltersAndRender() {
    syncWorkspaceUrl();
    updateCrossLinks();

    const scopeQuestions = getScopeQuestions();
    const filtered = filterQuestions(scopeQuestions);
    state.filteredQuestions = filtered;

    const totalPages = Math.max(1, Math.ceil(filtered.length / state.filter.pageSize));
    if (state.filter.page > totalPages) {
      state.filter.page = totalPages;
      syncWorkspaceUrl();
    }

    renderSidebar();
    renderHeader(scopeQuestions, filtered);
    renderPagination(filtered.length, totalPages);
    renderQuestionPage(filtered);
  }

  function renderSidebar() {
    const tree = document.getElementById("sidebarTree");
    if (!tree) return;

    const f = state.filter;
    const allStats = G.summarizeQuestionSet(state.subjectQuestions, state.progress);
    const chapters = Array.isArray(state.currentFiltersData?.chapters) ? state.currentFiltersData.chapters : [];

    const allBtn = `
      <button type="button" class="sidebar-item-btn ${!f.chapter_id && !f.subtopic ? "active" : ""}" data-nav-scope="all" data-ch-id="" data-subtopic="">
        <div class="sidebar-item-row">
          <span class="sidebar-item-title">All Chapters</span>
          <span class="sidebar-item-ratio">${allStats.attempted}/${allStats.total}</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill-correct" style="width: ${allStats.total ? ((allStats.correct / allStats.total) * 100).toFixed(1) : 0}%"></div>
          <div class="progress-fill-wrong" style="width: ${allStats.total ? ((allStats.wrong / allStats.total) * 100).toFixed(1) : 0}%"></div>
          <div class="progress-fill-reviewed" style="width: ${allStats.total ? ((allStats.reviewed / allStats.total) * 100).toFixed(1) : 0}%"></div>
        </div>
      </button>
    `;

    const chapterHtml = chapters
      .map((ch, idx) => {
        const chQs = state.subjectQuestions.filter((q) => q.chapter_id === ch.chapter_id);
        const chStats = G.summarizeQuestionSet(chQs, state.progress);
        const isChActive = f.chapter_id === ch.chapter_id;
        const subtopics = Array.isArray(ch.subtopics) ? ch.subtopics : [];

        const subHtml =
          isChActive && subtopics.length
            ? `
              <div class="sidebar-subtopics">
                ${subtopics
                  .map((st) => {
                    const stTitle = st.title || st.code || "";
                    const stNorm = stTitle.trim().toLowerCase();
                    const stQs = chQs.filter(
                      (q) =>
                        String(q.subtopic || "").trim().toLowerCase() === stNorm ||
                        (st.code &&
                          String(q.subtopic_code || "").trim().toLowerCase() === String(st.code).trim().toLowerCase())
                    );
                    const stStats = G.summarizeQuestionSet(stQs, state.progress);
                    const stActive =
                      f.subtopic &&
                      (f.subtopic.trim().toLowerCase() === stNorm ||
                        (st.code && f.subtopic.trim().toLowerCase() === String(st.code).trim().toLowerCase()));
                    return `
                      <button type="button" class="sidebar-item-btn sidebar-subtopic-btn ${stActive ? "active" : ""}" data-nav-scope="subtopic" data-ch-id="${G.escapeHtml(ch.chapter_id)}" data-subtopic="${G.escapeHtml(stTitle)}">
                        <div class="sidebar-item-row">
                          <span class="sidebar-item-title">${st.code ? `<span class="badge-mono">${G.escapeHtml(st.code)}</span> ` : ""}${G.escapeHtml(stTitle)}</span>
                          <span class="sidebar-item-ratio">${stStats.attempted}/${stQs.length || Number(st.count) || 0}</span>
                        </div>
                      </button>
                    `;
                  })
                  .join("")}
              </div>
            `
            : "";

        return `
          <div class="sidebar-chapter-group">
            <button type="button" class="sidebar-item-btn ${isChActive && !f.subtopic ? "active" : ""}" data-nav-scope="chapter" data-ch-id="${G.escapeHtml(ch.chapter_id)}" data-subtopic="">
              <div class="sidebar-item-row">
                <span class="sidebar-item-title">${idx + 1}. ${G.escapeHtml(ch.title)}</span>
                <span class="sidebar-item-ratio">${chStats.attempted}/${chQs.length || Number(ch.count) || 0}</span>
              </div>
              <div class="progress-track">
                <div class="progress-fill-correct" style="width: ${chQs.length ? ((chStats.correct / chQs.length) * 100).toFixed(1) : 0}%"></div>
                <div class="progress-fill-wrong" style="width: ${chQs.length ? ((chStats.wrong / chQs.length) * 100).toFixed(1) : 0}%"></div>
                <div class="progress-fill-reviewed" style="width: ${chQs.length ? ((chStats.reviewed / chQs.length) * 100).toFixed(1) : 0}%"></div>
              </div>
            </button>
            ${subHtml}
          </div>
        `;
      })
      .join("");

    tree.innerHTML = allBtn + chapterHtml;
  }

  function renderHeader(scopeQuestions, filtered) {
    const f = state.filter;
    const subName = state.currentFiltersData?.subject_name || state.currentSubject;
    const chapters = Array.isArray(state.currentFiltersData?.chapters) ? state.currentFiltersData.chapters : [];
    const activeCh = f.chapter_id ? chapters.find((c) => c.chapter_id === f.chapter_id) : null;

    const breadcrumbEl = document.getElementById("workoutBreadcrumb");
    const titleEl = document.getElementById("workoutTitle");
    const statsEl = document.getElementById("workoutStatsStrip");
    const mobileLabel = document.getElementById("mobileScopeLabel");
    const resetBtn = document.getElementById("resetChapterBtn");

    const modeLabel = state.source === "pyq" ? "Official PYQs" : "Practice Drills";
    const crumbs = [modeLabel, subName];
    if (activeCh) crumbs.push(activeCh.title);
    if (f.subtopic) crumbs.push(f.subtopic);

    if (breadcrumbEl) breadcrumbEl.textContent = crumbs.join(" / ");
    const heading = f.subtopic || (activeCh ? activeCh.title : `${subName} — ${modeLabel}`);
    if (titleEl) titleEl.textContent = heading;
    if (mobileLabel) mobileLabel.textContent = heading;
    if (resetBtn) resetBtn.textContent = activeCh ? "Reset Chapter" : "Reset Subject";

    const scopeStats = G.summarizeQuestionSet(scopeQuestions, state.progress);
    if (statsEl) {
      statsEl.innerHTML = `
        <span class="stat-inline">Showing: <strong>${filtered.length}</strong> / ${scopeQuestions.length}</span>
        <span class="stat-inline">Attempted: <strong>${scopeStats.attempted}</strong></span>
        <span class="stat-inline is-correct">Correct: <strong>${scopeStats.correct}</strong></span>
        <span class="stat-inline is-wrong">Wrong: <strong>${scopeStats.wrong}</strong></span>
        ${state.source === "pyq" ? `<span class="stat-inline">Reviewed: <strong>${scopeStats.reviewed}</strong></span>` : ""}
        <span class="stat-inline">Acc: <strong>${scopeStats.accuracy}</strong></span>
        <span class="stat-inline is-amber">Saved: <strong>${scopeStats.bookmarked}</strong></span>
      `;
    }
  }

  function renderPagination(totalItems, totalPages) {
    const f = state.filter;
    const start = totalItems === 0 ? 0 : (f.page - 1) * f.pageSize + 1;
    const end = Math.min(totalItems, f.page * f.pageSize);

    const html =
      totalItems === 0
        ? ""
        : `
          <div class="pagination-info">Showing ${start}–${end} of ${totalItems} questions</div>
          <div class="pagination-controls">
            <button type="button" class="btn btn-secondary btn-xs" data-page="${f.page - 1}" ${f.page <= 1 ? "disabled" : ""}>← Prev</button>
            <span class="pagination-page-label">Page ${f.page} / ${totalPages}</span>
            <button type="button" class="btn btn-secondary btn-xs" data-page="${f.page + 1}" ${f.page >= totalPages ? "disabled" : ""}>Next →</button>
          </div>
        `;

    const top = document.getElementById("paginationTop");
    const bottom = document.getElementById("paginationBottom");
    if (top) top.innerHTML = html;
    if (bottom) bottom.innerHTML = html;
  }

  function renderQuestionPage(filtered) {
    const container = document.getElementById("questionsList");
    if (!container) return;

    if (!state.subjectQuestions.length) {
      const sub = encodeURIComponent(state.currentSubject);
      container.innerHTML =
        state.source === "practice"
          ? `
            <div class="panel state-box">
              <p><strong>No practice drill problems are loaded for this subject yet.</strong></p>
              <p class="muted-text">Review the Revision Notes or drill the official 1987–2026 GATE PYQs in the meantime.</p>
              <div class="state-actions">
                <a href="pyqs.html?sub=${sub}" class="btn btn-primary btn-sm">Open Official PYQs</a>
                <a href="notes.html?sub=${sub}" class="btn btn-secondary btn-sm">Open Revision Notes</a>
              </div>
            </div>
          `
          : `<div class="panel state-box">No official PYQs found for this subject.</div>`;
      return;
    }

    if (!filtered.length) {
      container.innerHTML = `<div class="panel state-box">No questions match the current filters. Try clearing filters or choosing another chapter.</div>`;
      return;
    }

    const f = state.filter;
    const startIdx = (f.page - 1) * f.pageSize;
    const pageItems = filtered.slice(startIdx, startIdx + f.pageSize);

    container.innerHTML = pageItems.map(renderQuestionCard).join("");
    G.bindImageErrors(container, (img) => {
      const card = img.closest(".q-card");
      const details = card ? card.querySelector(".extracted-text-details") : null;
      if (details) details.open = true;
    });
    G.renderKaTeX(container);
  }

  function renderQuestionCard(q) {
    const entry = getProgressEntry(q.id);
    const status = entry?.status || "";
    const bookmarked = Boolean(entry?.bookmarked);
    const qType = String(q.type || "MCQ").toUpperCase();
    const refLabel = q.ref_code || q.id;
    const safeImages = (Array.isArray(q.images) ? q.images : []).filter(G.isSafeAssetUrl);
    const hasImages = safeImages.length > 0;
    const diff = q.difficulty ? String(q.difficulty).toLowerCase() : "";
    const isHighYield = G.isHighYieldSubject(q.subject_id || state.currentSubject) || String(q.tier || "").toLowerCase() === "high_yield";

    const marksParts = [];
    if (q.marks !== undefined && q.marks !== null && q.marks !== "") {
      marksParts.push(`+${q.marks}`);
      const neg = Number(q.negative_marks) || 0;
      marksParts.push(neg > 0 ? `-${neg}` : "0 neg");
    }

    const imagesHtml = hasImages
      ? `
        <div class="q-images-wrap">
          ${safeImages
            .map(
              (src, i) => `
              <div class="q-image-frame">
                <img
                  src="${G.encodeSafeUrl(src)}"
                  alt="Question ${G.escapeHtml(refLabel)} image ${i + 1}"
                  loading="lazy"
                  decoding="async"
                  class="zoomable-img"
                  data-zoom-src="${G.encodeSafeUrl(src)}"
                  data-zoom-caption="${G.escapeHtml(`Q ${refLabel}${q.year ? ` (${q.year})` : ""} — Image ${i + 1}/${safeImages.length}`)}"
                >
                <div class="q-image-hint">Click image to zoom</div>
              </div>
            `
            )
            .join("")}
        </div>
      `
      : "";

    const promptTextHtml = !hasImages
      ? `<div class="q-prompt-text">${q.question ? G.formatMarkdown(q.question) : `<span class="muted-text">No prompt text available.</span>`}</div>`
      : q.question
        ? `
          <details class="details-box extracted-text-details">
            <summary>Show extracted text</summary>
            <div class="details-content">${G.formatMarkdown(q.question)}</div>
          </details>
        `
        : "";

    const controlsHtml = renderAnswerControls(q, entry, hasImages);
    const answerKeyOpen = G.isAttemptStatus(status);
    const expectedText = G.formatCorrectAnswerLabel(q);
    const sourceText = G.formatSourceText(q);
    const solutionLabel = state.source === "practice" ? "Answer Key & 4-Part Worked Derivation" : "Answer Key & Source";

    const statusBadge =
      status === "correct"
        ? `<span class="badge badge-status-correct">Correct</span>`
        : status === "wrong"
          ? `<span class="badge badge-status-wrong">Wrong</span>`
          : status === "reviewed"
            ? `<span class="badge badge-status-reviewed">Reviewed</span>`
            : "";

    const sourceBadge =
      state.source === "practice"
        ? `<span class="badge badge-source-practice">Practice</span>`
        : `<span class="badge badge-source-pyq">PYQ</span>`;

    return `
      <article class="q-card ${status ? `is-${status}` : ""}" id="qcard-${G.escapeHtml(q.id)}" data-q-id="${G.escapeHtml(q.id)}">
        <div class="q-card-header">
          <div class="q-card-badges">
            <span class="badge badge-ref">${G.escapeHtml(refLabel)}</span>
            ${sourceBadge}
            ${isHighYield ? `<span class="badge badge-high-yield">High-Yield</span>` : ""}
            <span class="badge ${G.getTypeBadgeClass(qType)}">${G.escapeHtml(qType)}</span>
            ${q.year ? `<span class="badge badge-mono">${G.escapeHtml(q.year)}</span>` : ""}
            ${diff ? `<span class="badge ${G.getDiffBadgeClass(diff)}">${G.escapeHtml(diff)}</span>` : ""}
            ${q.subtopic ? `<span class="badge badge-subtopic" title="${G.escapeHtml(q.subtopic)}">${G.escapeHtml(q.subtopic_code ? `${q.subtopic_code} ${q.subtopic}` : q.subtopic)}</span>` : ""}
            ${marksParts.length ? `<span class="badge badge-mono">${G.escapeHtml(marksParts.join(" / "))}</span>` : ""}
            ${statusBadge}
          </div>
          <div class="q-card-actions">
            <button type="button" class="btn btn-outline btn-xs btn-bookmark ${bookmarked ? "is-saved" : ""}" data-action="bookmark" data-q-id="${G.escapeHtml(q.id)}" aria-pressed="${bookmarked ? "true" : "false"}">
              ${bookmarked ? "Saved" : "Save"}
            </button>
            <button type="button" class="btn btn-secondary btn-xs" data-action="ask-ai" data-q-id="${G.escapeHtml(q.id)}">
              Ask AI
            </button>
          </div>
        </div>

        <div class="q-card-body">
          ${imagesHtml}
          ${promptTextHtml}
          ${controlsHtml}

          <details class="details-box answer-key-details" ${answerKeyOpen ? "open" : ""}>
            <summary>${G.escapeHtml(solutionLabel)}</summary>
            <div class="details-content">
              <div class="answer-key-grid">
                <span>Answer: <span class="answer-key-val">${G.escapeHtml(expectedText)}</span></span>
                ${qType === "NAT" && q.answer_raw && String(q.answer_raw).trim() !== expectedText
                  ? `<span>Raw: <span class="badge-mono">${G.escapeHtml(q.answer_raw)}</span></span>`
                  : ""}
              </div>
              <div class="answer-source-line">Source: ${G.escapeHtml(sourceText)}</div>
              ${G.renderSolutionHtml(q)}
              <div class="answer-actions-row">
                <button type="button" class="btn btn-secondary btn-xs" data-action="ask-ai" data-q-id="${G.escapeHtml(q.id)}">Ask Gemini AI for Step-by-Step Derivation</button>
              </div>
            </div>
          </details>
        </div>
      </article>
    `;
  }

  function renderAnswerControls(q, entry, hasImages) {
    const qType = String(q.type || "MCQ").toUpperCase();
    const status = entry?.status || "";
    const letters = ["A", "B", "C", "D"];
    const options = Array.isArray(q.options) ? q.options : [];
    const showOptionText = !hasImages && options.length > 0;

    if (qType === "MCQ") {
      const correct = G.getSingleCorrectAnswer(q);
      const chosen = entry?.answer ? G.normalizeChoiceToken(entry.answer) : "";
      return `
        <div class="answer-controls">
          <div class="choice-row ${showOptionText ? "choice-row-stacked" : ""}">
            ${letters
              .map((letter, idx) => {
                let cls = "choice-btn";
                if (status && chosen) {
                  if (letter === chosen && letter === correct) cls += " is-correct";
                  else if (letter === chosen && letter !== correct) cls += " is-wrong";
                  else if (letter === correct) cls += " is-missed-correct";
                }
                const cleanOpt =
                  showOptionText && options[idx] !== undefined
                    ? String(options[idx]).replace(/^[A-Da-d]\)\s*/, "")
                    : "";
                const optText = cleanOpt
                  ? `<div class="choice-text">${G.formatMarkdown(cleanOpt)}</div>`
                  : "";
                return `
                  <button type="button" class="${cls}" data-action="mcq" data-q-id="${G.escapeHtml(q.id)}" data-letter="${letter}">
                    <span class="choice-letter">${letter}</span>
                    ${optText}
                  </button>
                `;
              })
              .join("")}
            ${status ? `<button type="button" class="btn btn-outline btn-xs" data-action="clear-attempt" data-q-id="${G.escapeHtml(q.id)}">Clear</button>` : ""}
          </div>
          ${status === "correct"
            ? `<div class="attempt-feedback is-correct">Correct (${G.escapeHtml(correct || G.formatCorrectAnswerLabel(q))})</div>`
            : status === "wrong"
              ? `<div class="attempt-feedback is-wrong">Wrong — you picked ${G.escapeHtml(chosen)}, correct is ${G.escapeHtml(correct || G.formatCorrectAnswerLabel(q))}</div>`
              : ""}
        </div>
      `;
    }

    if (qType === "MSQ") {
      const correctSet = G.parseChoiceSet(q.correct_answer ?? q.answer_raw);
      const selectedArr = state.pendingMSQ[q.id]
        ? state.pendingMSQ[q.id]
        : entry?.answer
          ? G.parseChoiceSet(entry.answer)
          : [];
      const selectedSet = new Set(selectedArr);
      return `
        <div class="answer-controls">
          <div class="choice-row ${showOptionText ? "choice-row-stacked" : ""}">
            ${letters
              .map((letter, idx) => {
                let cls = "choice-btn";
                if (status) {
                  if (selectedSet.has(letter) && correctSet.includes(letter)) cls += " is-correct";
                  else if (selectedSet.has(letter) && !correctSet.includes(letter)) cls += " is-wrong";
                  else if (correctSet.includes(letter)) cls += " is-missed-correct";
                } else if (selectedSet.has(letter)) {
                  cls += " is-selected";
                }
                const cleanOpt =
                  showOptionText && options[idx] !== undefined
                    ? String(options[idx]).replace(/^[A-Da-d]\)\s*/, "")
                    : "";
                const optText = cleanOpt
                  ? `<div class="choice-text">${G.formatMarkdown(cleanOpt)}</div>`
                  : "";
                return `
                  <button type="button" class="${cls}" data-action="msq-toggle" data-q-id="${G.escapeHtml(q.id)}" data-letter="${letter}" aria-pressed="${selectedSet.has(letter) ? "true" : "false"}">
                    <span class="choice-letter">${letter}</span>
                    ${optText}
                  </button>
                `;
              })
              .join("")}
          </div>
          <div class="choice-row">
            <button type="button" class="btn btn-primary btn-xs" data-action="msq-check" data-q-id="${G.escapeHtml(q.id)}">Check MSQ</button>
            ${status || selectedArr.length ? `<button type="button" class="btn btn-outline btn-xs" data-action="clear-attempt" data-q-id="${G.escapeHtml(q.id)}">Clear</button>` : ""}
            ${status === "correct"
              ? `<span class="attempt-feedback is-correct">Correct (${G.escapeHtml(correctSet.join(", "))})</span>`
              : status === "wrong"
                ? `<span class="attempt-feedback is-wrong">Wrong — correct set is ${G.escapeHtml(correctSet.join(", "))}</span>`
                : ""}
          </div>
        </div>
      `;
    }

    if (qType === "NAT") {
      const val = entry?.answer !== null && entry?.answer !== undefined ? String(entry.answer) : "";
      const expected = G.formatNATExpected(q);
      return `
        <div class="answer-controls">
          <div class="nat-row">
            <label for="nat-${G.escapeHtml(q.id)}" class="sr-only">Numerical answer for ${G.escapeHtml(q.ref_code || q.id)}</label>
            <input type="text" inputmode="decimal" id="nat-${G.escapeHtml(q.id)}" class="form-input nat-input ${status ? `is-${status}` : ""}" placeholder="Enter number..." value="${G.escapeHtml(val)}" data-q-id="${G.escapeHtml(q.id)}">
            <button type="button" class="btn btn-primary btn-xs" data-action="nat-check" data-q-id="${G.escapeHtml(q.id)}">Check Answer</button>
            ${status ? `<button type="button" class="btn btn-outline btn-xs" data-action="clear-attempt" data-q-id="${G.escapeHtml(q.id)}">Clear</button>` : ""}
          </div>
          ${status === "correct"
            ? `<div class="attempt-feedback is-correct">Correct — accepted: ${G.escapeHtml(expected)}</div>`
            : status === "wrong"
              ? `<div class="attempt-feedback is-wrong">Wrong — accepted: ${G.escapeHtml(expected)}</div>`
              : ""}
        </div>
      `;
    }

    return `
      <div class="answer-controls">
        <div class="choice-row">
          <button type="button" class="btn ${status === "reviewed" ? "btn-secondary" : "btn-primary"} btn-xs" data-action="subj-review" data-q-id="${G.escapeHtml(q.id)}">
            ${status === "reviewed" ? "Marked Reviewed" : "Reveal Answer Key / Mark Reviewed"}
          </button>
          ${status ? `<button type="button" class="btn btn-outline btn-xs" data-action="clear-attempt" data-q-id="${G.escapeHtml(q.id)}">Clear</button>` : ""}
          <span class="muted-text">No negative marks (self-review)</span>
        </div>
      </div>
    `;
  }

  function findQuestionById(qId) {
    return state.subjectQuestions.find((q) => q.id === qId) || null;
  }

  function refreshQuestionCardAndStats(q) {
    const existingCard = document.getElementById(`qcard-${q.id}`);
    if (existingCard) {
      const tmp = document.createElement("div");
      tmp.innerHTML = renderQuestionCard(q);
      const newCard = tmp.firstElementChild;
      if (newCard) {
        existingCard.replaceWith(newCard);
        G.bindImageErrors(newCard);
        G.renderKaTeX(newCard);
      }
    }
    const scopeQuestions = getScopeQuestions();
    renderSidebar();
    renderHeader(scopeQuestions, state.filteredQuestions);
  }

  function handleQuestionListClick(e) {
    const img = e.target.closest("[data-zoom-src]");
    if (img) {
      G.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCaption || img.alt);
      return;
    }

    const btn = e.target.closest("[data-action]");
    if (!btn) return;
    const action = btn.dataset.action;
    const qId = btn.dataset.qId;
    const q = findQuestionById(qId);
    if (!q) return;

    if (action === "bookmark") {
      const cur = getProgressEntry(qId);
      setProgressEntry(q, { bookmarked: !cur?.bookmarked });
      refreshQuestionCardAndStats(q);
      return;
    }

    if (action === "ask-ai") {
      G.openAITutorForQuestion(q, state.currentSubject);
      return;
    }

    if (action === "clear-attempt") {
      delete state.pendingMSQ[qId];
      setProgressEntry(q, { answer: null, status: null });
      refreshQuestionCardAndStats(q);
      return;
    }

    if (action === "mcq") {
      const letter = G.normalizeChoiceToken(btn.dataset.letter);
      const correct = G.getSingleCorrectAnswer(q);
      const isCorrect = Boolean(letter && correct && letter === correct);
      setProgressEntry(q, { answer: letter, status: isCorrect ? "correct" : "wrong" });
      refreshQuestionCardAndStats(q);
      return;
    }

    if (action === "msq-toggle") {
      const letter = G.normalizeChoiceToken(btn.dataset.letter);
      const existingEntry = getProgressEntry(qId);
      const current = state.pendingMSQ[qId]
        ? [...state.pendingMSQ[qId]]
        : existingEntry?.answer
          ? G.parseChoiceSet(existingEntry.answer)
          : [];
      const idx = current.indexOf(letter);
      if (idx >= 0) current.splice(idx, 1);
      else current.push(letter);
      current.sort();
      state.pendingMSQ[qId] = current;
      if (existingEntry?.status) {
        setProgressEntry(q, { answer: current.length ? current : null, status: null });
      }
      refreshQuestionCardAndStats(q);
      return;
    }

    if (action === "msq-check") {
      const existingEntry = getProgressEntry(qId);
      const selected = state.pendingMSQ[qId]
        ? [...new Set(state.pendingMSQ[qId])].sort()
        : existingEntry?.answer
          ? G.parseChoiceSet(existingEntry.answer)
          : [];
      if (!selected.length) return;
      const correctSet = G.parseChoiceSet(q.correct_answer ?? q.answer_raw);
      const isCorrect =
        correctSet.length > 0 &&
        selected.length === correctSet.length &&
        selected.every((v, i) => v === correctSet[i]);
      delete state.pendingMSQ[qId];
      setProgressEntry(q, { answer: selected, status: isCorrect ? "correct" : "wrong" });
      refreshQuestionCardAndStats(q);
      return;
    }

    if (action === "nat-check") {
      checkNATInput(q);
      return;
    }

    if (action === "subj-review") {
      setProgressEntry(q, { answer: "reviewed", status: "reviewed" });
      refreshQuestionCardAndStats(q);
    }
  }

  function handleQuestionListKeydown(e) {
    if (e.key === "Enter" && e.target.classList.contains("nat-input")) {
      const q = findQuestionById(e.target.dataset.qId);
      if (q) {
        e.preventDefault();
        checkNATInput(q);
      }
    }
  }

  function checkNATInput(q) {
    const input = document.getElementById(`nat-${q.id}`);
    if (!input) return;
    const raw = input.value.trim();
    const res = G.evaluateNAT(q, raw);
    if (!res.valid) {
      input.focus();
      return;
    }
    setProgressEntry(q, { answer: raw, status: res.isCorrect ? "correct" : "wrong" });
    refreshQuestionCardAndStats(q);
  }

  function handleResetProgress() {
    const scopeQuestions = getScopeQuestions();
    const label = state.filter.chapter_id ? "this chapter" : "this entire subject";
    if (!window.confirm(`Clear all ${state.source === "pyq" ? "PYQ" : "practice drill"} attempts for ${label}? (Bookmarks will be kept.)`)) {
      return;
    }
    scopeQuestions.forEach((q) => {
      delete state.pendingMSQ[q.id];
      const entry = getProgressEntry(q.id);
      if (!entry) return;
      if (entry.bookmarked) {
        setProgressEntry(q, { answer: null, status: null });
      } else {
        delete state.progress[q.id];
      }
    });
    G.saveProgress(state.progress);
    applyFiltersAndRender();
  }

  async function submitEvaluation() {
    const answers = {};
    state.subjectQuestions.forEach((q) => {
      const entry = getProgressEntry(q.id);
      if (
        entry &&
        G.isAttemptStatus(entry.status) &&
        entry.answer !== null &&
        entry.answer !== undefined &&
        entry.answer !== ""
      ) {
        answers[q.id] = entry.answer;
      }
    });

    if (!Object.keys(answers).length) {
      window.alert(`No attempted ${state.source === "pyq" ? "PYQ" : "practice"} questions found for this subject yet.`);
      return;
    }

    try {
      const evalData = await G.fetchJson(`${G.API_BASE}/api/quiz/evaluate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          subject_id: state.currentSubject,
          answers
        })
      });
      const subName = state.currentFiltersData?.subject_name || state.currentSubject;
      const modeLabel = state.source === "pyq" ? "Official PYQs" : "Practice Drills";
      // Show pool-accurate total when evaluating a single pool against backend's combined subject map
      const poolAdjusted = {
        ...evalData,
        total_questions: state.subjectQuestions.length,
        unattempted: Math.max(0, state.subjectQuestions.length - (Number(evalData.attempted) || 0))
      };
      G.showEvalModal(poolAdjusted, `${subName} — ${modeLabel}`);
    } catch (err) {
      console.error("Evaluation failed:", err);
      window.alert("Evaluation request failed. Check that the backend server is running.");
    }
  }
})();
