/**
 * mocks.js
 * 10-Test Full-Length GATE CS Mock Series controller for mocks.html.
 * Views:
 * 1. Lobby: GET /api/mocks + best past scores from localStorage (gate2027_mocks_v1)
 * 2. Live Exam: TCS iON-style distraction-free UI, 180:00 timer (pause/resume,
 *    <15 min warning, auto-submit at 0), GA/CS section tabs, 5-state Question Palette,
 *    virtual calculator (calculator.js), autosave in gate2027_mock_active_v1
 * 3. Score Report & Review: POST /api/mocks/{id}/evaluate, GA vs CS & Subject-wise
 *    tables, filterable question-by-question review with images, answers & derivations
 *
 * Depends on shared.js (window.GATE). Zero inline JS handlers.
 */

"use strict";

(function () {
  const G = window.GATE;

  const state = {
    mocksIndex: [],
    activeBlueprint: null,
    activeMockId: "",
    sections: [], // [{ code, name, items }]
    flatQuestions: [], // [{ ...item, section_code, global_idx, sec_idx }]
    currentSectionCode: "GA",
    currentQuestionIdx: 0, // index into flatQuestions
    answers: {}, // q_id -> "A" | ["A","C"] | "12.5"
    visited: {}, // q_id -> true
    marked: {}, // q_id -> true
    remainingSec: 180 * 60,
    totalDurationSec: 180 * 60,
    paused: false,
    timerHandle: null,
    isSubmitting: false,
    lastReport: null,
    reviewFilter: "all" // "all" | "wrong" | "unattempted" | "correct"
  };

  document.addEventListener("DOMContentLoaded", () => {
    G.initSharedModals({ getActiveSubject: () => "" });
    bindStaticControls();
    initMocksPage();
  });

  function showView(view) {
    const lobby = document.getElementById("mockLobbyView");
    const live = document.getElementById("mockLiveView");
    const report = document.getElementById("mockReportView");
    if (lobby) lobby.hidden = view !== "lobby";
    if (live) live.hidden = view !== "live";
    if (report) report.hidden = view !== "report";
    document.body.classList.toggle("is-mock-live", view === "live");
    if (view !== "live") stopTimer();
  }

  function bindStaticControls() {
    const pauseBtn = document.getElementById("examPauseBtn");
    if (pauseBtn) pauseBtn.addEventListener("click", togglePause);

    const submitTop = document.getElementById("examSubmitTopBtn");
    const submitPal = document.getElementById("examSubmitPaletteBtn");
    if (submitTop) submitTop.addEventListener("click", openSubmitModal);
    if (submitPal) submitPal.addEventListener("click", openSubmitModal);

    const exitBtn = document.getElementById("examExitBtn");
    if (exitBtn) {
      exitBtn.addEventListener("click", () => {
        persistActiveSession();
        if (window.confirm("Exit to the mock lobby? Your answers and remaining time are saved so you can resume.")) {
          showView("lobby");
          renderLobby();
        }
      });
    }

    const prevBtn = document.getElementById("examPrevBtn");
    if (prevBtn) prevBtn.addEventListener("click", () => moveRelative(-1));

    const clearBtn = document.getElementById("examClearBtn");
    if (clearBtn) clearBtn.addEventListener("click", clearCurrentResponse);

    const markNextBtn = document.getElementById("examMarkNextBtn");
    if (markNextBtn) {
      markNextBtn.addEventListener("click", () => {
        const q = getCurrentQuestion();
        if (q) state.marked[q.id] = true;
        persistActiveSession();
        moveRelative(1);
      });
    }

    const saveNextBtn = document.getElementById("examSaveNextBtn");
    if (saveNextBtn) {
      saveNextBtn.addEventListener("click", () => {
        const q = getCurrentQuestion();
        if (q) delete state.marked[q.id];
        persistActiveSession();
        moveRelative(1);
      });
    }

    const sectionTabs = document.getElementById("examSectionTabs");
    if (sectionTabs) {
      sectionTabs.addEventListener("click", (e) => {
        const tab = e.target.closest("[data-sec-code]");
        if (!tab) return;
        switchSection(tab.dataset.secCode);
      });
    }

    const palGrid = document.getElementById("examPaletteGrid");
    if (palGrid) {
      palGrid.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-global-idx]");
        if (!btn) return;
        goToQuestion(Number(btn.dataset.globalIdx));
      });
    }

    const qBody = document.getElementById("examQBody");
    if (qBody) {
      qBody.addEventListener("click", (e) => {
        const img = e.target.closest("[data-zoom-src]");
        if (img) G.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCaption || img.alt);
      });
      qBody.addEventListener("change", handleExamInputChange);
      qBody.addEventListener("input", handleExamNatInput);
    }

    // Submit confirmation modal
    const cancelX = document.getElementById("mockSubmitCancelX");
    const cancelBtn = document.getElementById("mockSubmitCancelBtn");
    const confirmBtn = document.getElementById("mockSubmitConfirmBtn");
    const overlay = document.getElementById("mockSubmitOverlay");
    if (cancelX) cancelX.addEventListener("click", () => G.closeModal(overlay));
    if (cancelBtn) cancelBtn.addEventListener("click", () => G.closeModal(overlay));
    if (overlay) {
      overlay.addEventListener("click", (e) => {
        if (e.target === overlay) G.closeModal(overlay);
      });
    }
    if (confirmBtn) {
      confirmBtn.addEventListener("click", () => {
        G.closeModal(overlay);
        submitExam();
      });
    }

    // Lobby clicks
    const lobby = document.getElementById("mockLobbyView");
    if (lobby) {
      lobby.addEventListener("click", (e) => {
        const startBtn = e.target.closest("[data-action='start-mock']");
        if (startBtn) {
          startMock(startBtn.dataset.mockId, false);
          return;
        }
        const resumeBtn = e.target.closest("[data-action='resume-mock']");
        if (resumeBtn) {
          startMock(resumeBtn.dataset.mockId, true);
          return;
        }
        const discardBtn = e.target.closest("[data-action='discard-active']");
        if (discardBtn) {
          if (window.confirm("Discard the saved in-progress mock attempt?")) {
            G.saveActiveMockSession(null);
            renderLobby();
          }
        }
      });
    }

    // Report clicks
    const reportView = document.getElementById("mockReportView");
    if (reportView) {
      reportView.addEventListener("click", (e) => {
        const img = e.target.closest("[data-zoom-src]");
        if (img) {
          G.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCaption || img.alt);
          return;
        }
        const filterBtn = e.target.closest("[data-review-filter]");
        if (filterBtn) {
          state.reviewFilter = filterBtn.dataset.reviewFilter;
          renderReportReviewList();
          return;
        }
        const backBtn = e.target.closest("[data-action='back-lobby']");
        if (backBtn) {
          G.updateUrlParams({ mock: "" });
          showView("lobby");
          renderLobby();
          return;
        }
        const retakeBtn = e.target.closest("[data-action='retake-mock']");
        if (retakeBtn) {
          startMock(retakeBtn.dataset.mockId, false);
          return;
        }
        const aiBtn = e.target.closest("[data-action='ask-ai-review']");
        if (aiBtn) {
          const item = (state.lastReport?.breakdown || []).find((b) => b.id === aiBtn.dataset.qId);
          if (item) G.openAITutorForQuestion(item, item.subject_id);
        }
      });
    }
  }

  async function initMocksPage() {
    const grid = document.getElementById("mockCardsGrid");
    try {
      const data = await G.fetchJson(`${G.API_BASE}/api/mocks`);
      state.mocksIndex = Array.isArray(data.mocks) ? data.mocks : Array.isArray(data) ? data : [];
      renderLobby();

      const params = new URLSearchParams(window.location.search);
      const mockParam = params.get("mock");
      if (mockParam && state.mocksIndex.some((m) => (m.id || m.mock_id) === mockParam)) {
        const saved = G.loadActiveMockSession();
        const shouldResume = Boolean(saved && saved.mock_id === mockParam);
        await startMock(mockParam, shouldResume);
      }
    } catch (err) {
      console.error("Failed to load mocks:", err);
      if (grid) {
        grid.innerHTML = `<div class="panel state-box state-box-error">Failed to load mock tests from backend API. Make sure the FastAPI server is running.</div>`;
      }
    }
  }

  /* ========================================================================
     1. LOBBY VIEW
     ======================================================================== */
  function renderLobby() {
    const grid = document.getElementById("mockCardsGrid");
    const activeBanner = document.getElementById("mockActiveBanner");
    const history = G.loadMockHistory();
    const savedActive = G.loadActiveMockSession();

    const completedEntries = Object.values(history).filter((h) => Number(h?.attempt_count) > 0);
    const totalMocks = state.mocksIndex.length || 10;
    const bestScores = completedEntries.map((h) => Number(h.best_score)).filter((n) => Number.isFinite(n));

    const completedEl = document.getElementById("mockCompletedCount");
    const bestEl = document.getElementById("mockBestOverall");
    const avgEl = document.getElementById("mockAvgBest");
    if (completedEl) completedEl.textContent = `${completedEntries.length} / ${totalMocks}`;
    if (bestEl) bestEl.textContent = bestScores.length ? `${Math.max(...bestScores).toFixed(2)}/100` : "—";
    if (avgEl) {
      const avg = bestScores.length ? bestScores.reduce((a, b) => a + b, 0) / bestScores.length : 0;
      avgEl.textContent = bestScores.length ? `${avg.toFixed(1)}/100` : "—";
    }

    if (activeBanner) {
      if (savedActive && savedActive.mock_id) {
        const answeredCount = Object.values(savedActive.answers || {}).filter(hasAnswerValue).length;
        activeBanner.hidden = false;
        activeBanner.className = "mock-strip";
        activeBanner.innerHTML = `
          <div class="mock-strip-info">
            <div class="mock-strip-title">
              <span>In-Progress Attempt Saved: ${G.escapeHtml(savedActive.title || savedActive.mock_id)}</span>
              <span class="badge badge-high-yield">${formatTime(savedActive.remaining_sec ?? 0)} left</span>
            </div>
            <div class="mock-strip-meta">${answeredCount} question${answeredCount === 1 ? "" : "s"} answered so far. Resume right where you left off.</div>
          </div>
          <div class="mock-strip-actions">
            <button type="button" class="btn btn-primary btn-sm" data-action="resume-mock" data-mock-id="${G.escapeHtml(savedActive.mock_id)}">Resume Exam →</button>
            <button type="button" class="btn btn-outline-danger btn-sm" data-action="discard-active">Discard</button>
          </div>
        `;
      } else {
        activeBanner.hidden = true;
      }
    }

    if (!grid) return;
    if (!state.mocksIndex.length) {
      grid.innerHTML = `
        <div class="panel state-box">
          <p><strong>No mock test blueprints are available yet.</strong></p>
          <p class="muted-text">Use Chapter PYQs and Practice Drills while the 10-test mock series is built.</p>
          <div class="state-actions">
            <a href="pyqs.html" class="btn btn-primary btn-sm">Chapter PYQs</a>
            <a href="workout.html" class="btn btn-secondary btn-sm">Practice Drills</a>
          </div>
        </div>
      `;
      return;
    }

    grid.innerHTML = state.mocksIndex
      .map((m) => {
        const mockId = m.id || m.mock_id;
        const duration = Number(m.duration_minutes) || 180;
        const totalQs = Number(m.total_questions) || 65;
        const totalMarks = Number(m.total_marks) || 100;
        const gaMarks = m.sections_summary?.GA ?? 15;
        const csMarks = m.sections_summary?.CS ?? Math.max(0, totalMarks - gaMarks);
        const typeMix = m.type_mix && typeof m.type_mix === "object"
          ? ["MCQ", "MSQ", "NAT"].filter((t) => Number(m.type_mix[t]) > 0).map((t) => `${t}: ${m.type_mix[t]}`).join(" · ")
          : "";
        const pyqCount = m.pyq_count ?? m.source_mix?.pyq ?? m.source_mix?.PYQ ?? null;
        const pracCount = m.practice_count ?? m.source_mix?.practice ?? m.source_mix?.Practice ?? null;
        const hist = history[mockId];
        const hasBest = hist && Number(hist.attempt_count) > 0;
        const isSaved = savedActive && savedActive.mock_id === mockId;

        return `
          <article class="mock-card ${hasBest ? "is-completed" : ""}">
            <div class="mock-card-head">
              <div>
                <h2 class="mock-card-title">${G.escapeHtml(m.title || mockId)}</h2>
                ${m.focus || m.description ? `<p class="mock-card-focus">${G.escapeHtml(m.focus || m.description)}</p>` : ""}
              </div>
              <span class="badge badge-mono">${G.escapeHtml(mockId)}</span>
            </div>

            <div class="mock-meta-badges">
              <span class="badge badge-mono">${duration} min</span>
              <span class="badge badge-mono">${totalQs} Qs / ${totalMarks} Marks</span>
              <span class="badge">GA: ${G.escapeHtml(gaMarks)}M · CS: ${G.escapeHtml(csMarks)}M</span>
              ${typeMix ? `<span class="badge badge-mono">${G.escapeHtml(typeMix)}</span>` : ""}
              ${pyqCount !== null || pracCount !== null
                ? `<span class="badge badge-source-pyq">PYQ: ${G.escapeHtml(pyqCount ?? 0)}</span><span class="badge badge-source-practice">Practice: ${G.escapeHtml(pracCount ?? 0)}</span>`
                : ""}
            </div>

            ${hasBest
              ? `
                <div class="mock-card-score">
                  <span>Best: <strong>${Number(hist.best_score).toFixed(2)} / ${G.escapeHtml(hist.max_marks ?? totalMarks)}</strong> (${Number(hist.best_percentage).toFixed(1)}%)</span>
                  <span>Attempts: ${Number(hist.attempt_count)}</span>
                </div>
              `
              : ""}

            <div class="mock-card-actions">
              ${isSaved
                ? `<button type="button" class="btn btn-primary btn-sm" data-action="resume-mock" data-mock-id="${G.escapeHtml(mockId)}">Resume Saved</button>
                   <button type="button" class="btn btn-outline btn-sm" data-action="start-mock" data-mock-id="${G.escapeHtml(mockId)}">Restart Fresh</button>`
                : `<button type="button" class="btn btn-primary btn-sm" data-action="start-mock" data-mock-id="${G.escapeHtml(mockId)}">${hasBest ? "Retake Mock" : "Start Mock Exam"}</button>`}
            </div>
          </article>
        `;
      })
      .join("");
  }

  /* ========================================================================
     2. LIVE EXAM VIEW
     ======================================================================== */
  async function startMock(mockId, resume) {
    try {
      const bp = await G.fetchJson(`${G.API_BASE}/api/mocks/${encodeURIComponent(mockId)}`);
      state.activeBlueprint = bp;
      state.activeMockId = bp.id || mockId;
      state.sections = Array.isArray(bp.sections) ? bp.sections : [];
      state.flatQuestions = [];

      state.sections.forEach((sec) => {
        const items = Array.isArray(sec.items) ? sec.items : [];
        items.forEach((item, secIdx) => {
          state.flatQuestions.push({
            ...item,
            section_code: sec.code,
            sec_idx: secIdx,
            global_idx: state.flatQuestions.length
          });
        });
      });

      if (!state.flatQuestions.length) {
        window.alert("This mock blueprint has no questions.");
        return;
      }

      const durationSec = (Number(bp.duration_minutes) || 180) * 60;
      state.totalDurationSec = durationSec;

      const saved = resume ? G.loadActiveMockSession() : null;
      if (saved && saved.mock_id === state.activeMockId) {
        state.answers = saved.answers && typeof saved.answers === "object" ? saved.answers : {};
        state.visited = saved.visited && typeof saved.visited === "object" ? saved.visited : {};
        state.marked = saved.marked && typeof saved.marked === "object" ? saved.marked : {};
        state.remainingSec = Number.isFinite(Number(saved.remaining_sec))
          ? Math.max(0, Math.min(durationSec, Number(saved.remaining_sec)))
          : durationSec;
        state.currentQuestionIdx = Math.max(
          0,
          Math.min(state.flatQuestions.length - 1, Number(saved.current_idx) || 0)
        );
      } else {
        state.answers = {};
        state.visited = {};
        state.marked = {};
        state.remainingSec = durationSec;
        state.currentQuestionIdx = 0;
      }

      state.paused = false;
      state.isSubmitting = false;

      const titleEl = document.getElementById("examTitle");
      if (titleEl) titleEl.textContent = bp.title || mockId;

      const pauseBtn = document.getElementById("examPauseBtn");
      if (pauseBtn) pauseBtn.textContent = "Pause";
      const pausedBanner = document.getElementById("examPausedBanner");
      if (pausedBanner) pausedBanner.hidden = true;

      G.updateUrlParams({ mock: state.activeMockId });
      showView("live");
      goToQuestion(state.currentQuestionIdx);
      updateTimerDisplay();
      startTimer();
    } catch (err) {
      console.error("Failed to start mock:", err);
      window.alert(`Could not load mock '${mockId}': ${err.message}`);
    }
  }

  function startTimer() {
    stopTimer();
    state.timerHandle = window.setInterval(() => {
      if (state.paused || state.isSubmitting) return;
      state.remainingSec = Math.max(0, state.remainingSec - 1);
      updateTimerDisplay();
      if (state.remainingSec % 10 === 0) persistActiveSession();
      if (state.remainingSec <= 0) {
        stopTimer();
        submitExam(true);
      }
    }, 1000);
  }

  function stopTimer() {
    if (state.timerHandle !== null) {
      window.clearInterval(state.timerHandle);
      state.timerHandle = null;
    }
  }

  function togglePause() {
    state.paused = !state.paused;
    const pauseBtn = document.getElementById("examPauseBtn");
    const banner = document.getElementById("examPausedBanner");
    if (pauseBtn) pauseBtn.textContent = state.paused ? "Resume" : "Pause";
    if (banner) banner.hidden = !state.paused;
    persistActiveSession();
  }

  function formatTime(sec) {
    const s = Math.max(0, Math.floor(Number(sec) || 0));
    const hrs = Math.floor(s / 3600);
    const mins = Math.floor((s % 3600) / 60);
    const rem = s % 60;
    const totalMins = hrs * 60 + mins;
    return `${String(totalMins).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
  }

  function updateTimerDisplay() {
    const el = document.getElementById("examTimer");
    const warnBanner = document.getElementById("examWarningBanner");
    if (el) {
      el.textContent = formatTime(state.remainingSec);
      el.classList.toggle("is-warn", state.remainingSec <= 1800 && state.remainingSec > 900);
      el.classList.toggle("is-critical", state.remainingSec <= 900);
    }
    if (warnBanner) warnBanner.hidden = state.remainingSec > 900;
  }

  function persistActiveSession() {
    if (!state.activeMockId || state.isSubmitting) return;
    G.saveActiveMockSession({
      mock_id: state.activeMockId,
      title: state.activeBlueprint?.title || state.activeMockId,
      answers: state.answers,
      visited: state.visited,
      marked: state.marked,
      remaining_sec: state.remainingSec,
      current_idx: state.currentQuestionIdx
    });
  }

  function hasAnswerValue(val) {
    if (val === null || val === undefined) return false;
    if (Array.isArray(val)) return val.length > 0;
    return String(val).trim() !== "";
  }

  function getQuestionPaletteStatus(qId) {
    const visited = Boolean(state.visited[qId]);
    const answered = hasAnswerValue(state.answers[qId]);
    const marked = Boolean(state.marked[qId]);
    if (!visited) return "not-visited";
    if (answered && marked) return "answered-marked";
    if (marked) return "marked";
    if (answered) return "answered";
    return "not-answered";
  }

  function getCurrentQuestion() {
    return state.flatQuestions[state.currentQuestionIdx] || null;
  }

  function switchSection(secCode) {
    const first = state.flatQuestions.find((q) => q.section_code === secCode);
    if (first) goToQuestion(first.global_idx);
  }

  function goToQuestion(globalIdx) {
    const safeIdx = Math.max(0, Math.min(state.flatQuestions.length - 1, globalIdx));
    state.currentQuestionIdx = safeIdx;
    const q = state.flatQuestions[safeIdx];
    state.currentSectionCode = q.section_code;
    state.visited[q.id] = true;

    persistActiveSession();
    renderSectionTabs();
    renderCurrentQuestion();
    renderPalette();
    updateNavButtons();
  }

  function moveRelative(delta) {
    const next = state.currentQuestionIdx + delta;
    if (next >= 0 && next < state.flatQuestions.length) {
      goToQuestion(next);
    } else {
      // Refresh palette status when staying at boundary
      renderPalette();
      renderSectionTabs();
    }
  }

  function clearCurrentResponse() {
    const q = getCurrentQuestion();
    if (!q) return;
    delete state.answers[q.id];
    persistActiveSession();
    renderCurrentQuestion();
    renderPalette();
    renderSectionTabs();
  }

  function updateNavButtons() {
    const prevBtn = document.getElementById("examPrevBtn");
    const saveNextBtn = document.getElementById("examSaveNextBtn");
    if (prevBtn) prevBtn.disabled = state.currentQuestionIdx <= 0;
    if (saveNextBtn) {
      saveNextBtn.textContent =
        state.currentQuestionIdx >= state.flatQuestions.length - 1 ? "Save Response" : "Save & Next →";
    }
  }

  function renderSectionTabs() {
    const container = document.getElementById("examSectionTabs");
    if (!container) return;
    container.innerHTML = state.sections
      .map((sec) => {
        const items = Array.isArray(sec.items) ? sec.items : [];
        const ansCount = items.filter((it) => hasAnswerValue(state.answers[it.id])).length;
        const active = sec.code === state.currentSectionCode;
        return `
          <button type="button" role="tab" class="exam-sec-tab ${active ? "active" : ""}" aria-selected="${active ? "true" : "false"}" data-sec-code="${G.escapeHtml(sec.code)}">
            <span>${G.escapeHtml(sec.name || sec.code)}</span>
            <span class="badge badge-mono">${ansCount}/${items.length}</span>
          </button>
        `;
      })
      .join("");
  }

  function renderCurrentQuestion() {
    const q = getCurrentQuestion();
    const headLeft = document.getElementById("examQHeaderLeft");
    const headRight = document.getElementById("examQHeaderRight");
    const body = document.getElementById("examQBody");
    if (!q || !body) return;

    const qType = String(q.type || "MCQ").toUpperCase();
    const marks = Number(q.marks) || 1;
    const neg = Number(q.negative_marks) || 0;
    const negLabel = neg > 0 ? `-${neg}` : "0 neg";
    const isHighYield = G.isHighYieldSubject(q.subject_id);
    const isPractice = String(q.source_type || "").toLowerCase() === "practice";

    if (headLeft) {
      headLeft.innerHTML = `
        <span class="exam-q-num">Q${q.global_idx + 1} / ${state.flatQuestions.length}</span>
        <span class="badge ${G.getTypeBadgeClass(qType)}">${G.escapeHtml(qType)}</span>
        <span class="badge badge-mono">${G.escapeHtml(`+${marks} / ${negLabel}`)}</span>
      `;
    }

    if (headRight) {
      headRight.innerHTML = `
        <span class="badge">${G.escapeHtml(q.subject_name || q.subject_id)}</span>
        <span class="badge ${isPractice ? "badge-source-practice" : "badge-source-pyq"}">${isPractice ? "Practice" : "PYQ"}</span>
        ${isHighYield ? `<span class="badge badge-high-yield">High-Yield</span>` : ""}
      `;
    }

    const safeImages = (Array.isArray(q.images) ? q.images : []).filter(G.isSafeAssetUrl);
    const hasImages = safeImages.length > 0;
    const imagesHtml = hasImages
      ? `
        <div class="q-images-wrap">
          ${safeImages
            .map(
              (src, i) => `
                <div class="mock-image-frame">
                  <img
                    src="${G.encodeSafeUrl(src)}"
                    alt="Question ${q.global_idx + 1} image ${i + 1}"
                    class="zoomable-img"
                    data-zoom-src="${G.encodeSafeUrl(src)}"
                    data-zoom-caption="${G.escapeHtml(`Mock Q${q.global_idx + 1} — Image ${i + 1}/${safeImages.length}`)}"
                  >
                  <div class="q-image-hint">Click image to zoom</div>
                </div>
              `
            )
            .join("")}
        </div>
      `
      : "";

    const promptHtml = !hasImages
      ? `<div class="q-prompt-text">${q.question ? G.formatMarkdown(q.question) : `<span class="muted-text">No prompt text available.</span>`}</div>`
      : "";

    body.innerHTML = `${imagesHtml}${promptHtml}${renderExamInputs(q, hasImages)}`;
    G.bindImageErrors(body);
    G.renderKaTeX(body);
  }

  function renderExamInputs(q, hasImages) {
    const qType = String(q.type || "MCQ").toUpperCase();
    const current = state.answers[q.id];
    const letters = ["A", "B", "C", "D"];
    const options = Array.isArray(q.options) ? q.options : [];
    const showOptionText = !hasImages && options.length > 0;

    if (qType === "MCQ") {
      const selected = current ? G.normalizeChoiceToken(current) : "";
      return `
        <div class="exam-options-list" role="radiogroup" aria-label="MCQ options">
          ${letters
            .map((letter, idx) => {
              const checked = selected === letter;
              const optText =
                showOptionText && options[idx] !== undefined
                  ? `<span class="choice-text">${G.formatMarkdown(String(options[idx]).replace(/^[A-Da-d]\)\s*/, ""))}</span>`
                  : `<span class="choice-text">Option ${letter}</span>`;
              return `
                <label class="exam-option-row ${checked ? "is-selected" : ""}">
                  <input type="radio" class="exam-option-input" name="mock-opt-${G.escapeHtml(q.id)}" value="${letter}" data-q-id="${G.escapeHtml(q.id)}" data-q-type="MCQ" ${checked ? "checked" : ""}>
                  <span class="choice-letter">${letter}.</span>
                  ${optText}
                </label>
              `;
            })
            .join("")}
        </div>
      `;
    }

    if (qType === "MSQ") {
      const selectedSet = new Set(Array.isArray(current) ? current.map(G.normalizeChoiceToken) : []);
      return `
        <div class="exam-options-list" role="group" aria-label="MSQ options">
          <div class="muted-text">Select one or more options (zero negative marking).</div>
          ${letters
            .map((letter, idx) => {
              const checked = selectedSet.has(letter);
              const optText =
                showOptionText && options[idx] !== undefined
                  ? `<span class="choice-text">${G.formatMarkdown(String(options[idx]).replace(/^[A-Da-d]\)\s*/, ""))}</span>`
                  : `<span class="choice-text">Option ${letter}</span>`;
              return `
                <label class="exam-option-row ${checked ? "is-selected" : ""}">
                  <input type="checkbox" class="exam-option-input" value="${letter}" data-q-id="${G.escapeHtml(q.id)}" data-q-type="MSQ" ${checked ? "checked" : ""}>
                  <span class="choice-letter">${letter}.</span>
                  ${optText}
                </label>
              `;
            })
            .join("")}
        </div>
      `;
    }

    if (qType === "NAT") {
      const val = current !== undefined && current !== null ? String(current) : "";
      return `
        <div class="nat-row">
          <label for="mock-nat-input"><strong>Enter Numerical Answer:</strong></label>
          <input type="text" inputmode="decimal" id="mock-nat-input" class="form-input nat-input" value="${G.escapeHtml(val)}" placeholder="e.g. 42 or 3.14" data-q-id="${G.escapeHtml(q.id)}" data-q-type="NAT">
          <span class="muted-text">Use the floating TCS iON Calculator if needed.</span>
        </div>
      `;
    }

    return `<p class="muted-text">Subjective / non-auto-graded item (0 negative marks).</p>`;
  }

  function handleExamInputChange(e) {
    const input = e.target;
    if (!input.classList.contains("exam-option-input")) return;
    const qId = input.dataset.qId;
    const qType = input.dataset.qType;
    if (!qId) return;

    if (qType === "MCQ") {
      state.answers[qId] = G.normalizeChoiceToken(input.value);
      document.querySelectorAll("#examQBody .exam-option-row").forEach((row) => {
        const radio = row.querySelector("input");
        row.classList.toggle("is-selected", Boolean(radio && radio.checked));
      });
    } else if (qType === "MSQ") {
      const checked = Array.from(
        document.querySelectorAll(`#examQBody input[data-q-id="${CSS.escape(qId)}"]:checked`)
      )
        .map((el) => G.normalizeChoiceToken(el.value))
        .sort();
      if (checked.length) state.answers[qId] = checked;
      else delete state.answers[qId];
      const row = input.closest(".exam-option-row");
      if (row) row.classList.toggle("is-selected", input.checked);
    }

    persistActiveSession();
    renderPalette();
    renderSectionTabs();
  }

  function handleExamNatInput(e) {
    const input = e.target;
    if (input.dataset.qType !== "NAT") return;
    const qId = input.dataset.qId;
    const val = input.value.trim();
    if (val) state.answers[qId] = val;
    else delete state.answers[qId];
    persistActiveSession();
    renderPalette();
    renderSectionTabs();
  }

  function getStatusCounts() {
    const counts = {
      answered: 0,
      "not-answered": 0,
      marked: 0,
      "answered-marked": 0,
      "not-visited": 0
    };
    state.flatQuestions.forEach((q) => {
      counts[getQuestionPaletteStatus(q.id)]++;
    });
    return counts;
  }

  function renderPalette() {
    const legendEl = document.getElementById("examPaletteLegend");
    const titleEl = document.getElementById("examPaletteTitle");
    const gridEl = document.getElementById("examPaletteGrid");
    if (!gridEl) return;

    const counts = getStatusCounts();
    if (legendEl) {
      legendEl.innerHTML = `
        <div class="legend-item"><span class="legend-chip st-answered">${counts.answered}</span><span>Answered</span></div>
        <div class="legend-item"><span class="legend-chip st-not-answered">${counts["not-answered"]}</span><span>Not Answered</span></div>
        <div class="legend-item"><span class="legend-chip st-marked">${counts.marked}</span><span>Marked</span></div>
        <div class="legend-item"><span class="legend-chip st-answered-marked">${counts["answered-marked"]}</span><span>Ans &amp; Marked</span></div>
        <div class="legend-item"><span class="legend-chip st-not-visited">${counts["not-visited"]}</span><span>Not Visited</span></div>
      `;
    }

    const activeSec = state.sections.find((s) => s.code === state.currentSectionCode);
    if (titleEl) {
      titleEl.textContent = `${activeSec ? activeSec.name : state.currentSectionCode} Palette`;
    }

    const secItems = state.flatQuestions.filter((q) => q.section_code === state.currentSectionCode);
    gridEl.innerHTML = secItems
      .map((q) => {
        const st = getQuestionPaletteStatus(q.id);
        const isCurrent = q.global_idx === state.currentQuestionIdx;
        return `
          <button type="button" class="pal-btn st-${st} ${isCurrent ? "is-current" : ""}" data-global-idx="${q.global_idx}" aria-label="Question ${q.global_idx + 1}, ${st.replace("-", " ")}">
            ${q.global_idx + 1}
          </button>
        `;
      })
      .join("");
  }

  function openSubmitModal() {
    const overlay = document.getElementById("mockSubmitOverlay");
    const summary = document.getElementById("mockSubmitSummary");
    if (!overlay || !summary) return;

    const counts = getStatusCounts();
    const totalAnswered = counts.answered + counts["answered-marked"];
    summary.innerHTML = `
      <p style="margin-bottom: 0.75rem;">Ready to submit <strong>${G.escapeHtml(state.activeBlueprint?.title || state.activeMockId)}</strong>?</p>
      <div class="eval-grid">
        <div class="kpi-card"><span class="kpi-label">Answered</span><span class="kpi-value kpi-green">${totalAnswered}</span></div>
        <div class="kpi-card"><span class="kpi-label">Marked</span><span class="kpi-value">${counts.marked + counts["answered-marked"]}</span></div>
        <div class="kpi-card"><span class="kpi-label">Unanswered</span><span class="kpi-value kpi-red">${state.flatQuestions.length - totalAnswered}</span></div>
        <div class="kpi-card"><span class="kpi-label">Time Left</span><span class="kpi-value kpi-blue">${formatTime(state.remainingSec)}</span></div>
      </div>
    `;

    overlay.classList.add("active");
    overlay.setAttribute("aria-hidden", "false");
  }

  async function submitExam(isAuto = false) {
    if (state.isSubmitting) return;
    state.isSubmitting = true;
    stopTimer();

    const timeTakenSec = Math.max(0, state.totalDurationSec - state.remainingSec);

    try {
      const report = await G.fetchJson(
        `${G.API_BASE}/api/mocks/${encodeURIComponent(state.activeMockId)}/evaluate`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ answers: state.answers })
        }
      );

      report.time_taken_sec = timeTakenSec;
      report.auto_submitted = isAuto;
      state.lastReport = report;
      state.reviewFilter = "all";

      G.saveMockAttempt(state.activeMockId, {
        title: report.title || state.activeBlueprint?.title || state.activeMockId,
        total_score: report.total_score,
        max_marks: report.max_marks,
        percentage: report.percentage,
        correct: report.correct,
        incorrect: report.incorrect,
        unattempted: report.unattempted,
        attempted: report.attempted,
        time_taken_sec: timeTakenSec
      });
      G.saveActiveMockSession(null);

      showView("report");
      renderReportView();
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      state.isSubmitting = false;
      console.error("Mock evaluation failed:", err);
      window.alert(`Evaluation failed: ${err.message}. Your answers remain saved.`);
      if (!state.paused && state.remainingSec > 0) startTimer();
    }
  }

  /* ========================================================================
     3. SCORE REPORT & REVIEW VIEW
     ======================================================================== */
  function renderReportView() {
    const container = document.getElementById("mockReportView");
    const r = state.lastReport;
    if (!container || !r) return;

    const graded = (Number(r.correct) || 0) + (Number(r.incorrect) || 0);
    const accuracy = graded > 0 ? `${Math.round((Number(r.correct) / graded) * 100)}%` : "—";
    const secRows = Object.entries(r.section_breakdown || {});
    const subRows = Object.values(r.subject_breakdown || {}).sort((a, b) => (b.max_marks || 0) - (a.max_marks || 0));

    container.innerHTML = `
      <div class="report-stack">
        <section class="panel report-hero">
          <div>
            <div class="breadcrumb">${r.auto_submitted ? "Auto-submitted at 00:00 · " : ""}Score Report &amp; Review</div>
            <h1 class="page-title">${G.escapeHtml(r.title || r.mock_id)}</h1>
            <div class="muted-text">Time taken: ${formatTime(r.time_taken_sec || 0)} · Attempted: ${G.escapeHtml(r.attempted ?? 0)} / ${G.escapeHtml(r.total_questions ?? 0)}</div>
          </div>
          <div style="text-align: right;">
            <div class="report-score-big">${G.escapeHtml(r.total_score ?? 0)} / ${G.escapeHtml(r.max_marks ?? 100)}</div>
            <div class="muted-text">Score %: <strong>${G.escapeHtml(r.percentage ?? 0)}%</strong> · Accuracy: <strong>${accuracy}</strong></div>
          </div>
        </section>

        <section class="kpi-grid">
          <div class="kpi-card"><span class="kpi-label">Attempted</span><span class="kpi-value">${G.escapeHtml(r.attempted ?? 0)}</span></div>
          <div class="kpi-card"><span class="kpi-label">Correct</span><span class="kpi-value kpi-green">${G.escapeHtml(r.correct ?? 0)}</span></div>
          <div class="kpi-card"><span class="kpi-label">Incorrect</span><span class="kpi-value kpi-red">${G.escapeHtml(r.incorrect ?? 0)}</span></div>
          <div class="kpi-card"><span class="kpi-label">Unattempted</span><span class="kpi-value">${G.escapeHtml(r.unattempted ?? 0)}</span></div>
          <div class="kpi-card"><span class="kpi-label">Accuracy</span><span class="kpi-value kpi-blue">${accuracy}</span></div>
          <div class="kpi-card"><span class="kpi-label">Time Used</span><span class="kpi-value">${formatTime(r.time_taken_sec || 0)}</span></div>
        </section>

        <div class="report-grid-2">
          <section class="panel">
            <h2 class="nb-section-title" style="margin-bottom: 0.6rem;">Section Breakdown (GA vs CS)</h2>
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Section</th>
                    <th class="num-col">Score</th>
                    <th class="num-col">Correct</th>
                    <th class="num-col">Wrong</th>
                    <th class="num-col">Skipped</th>
                    <th class="num-col">Acc</th>
                  </tr>
                </thead>
                <tbody>
                  ${secRows
                    .map(([code, st]) => {
                      const g = (st.correct || 0) + (st.incorrect || 0);
                      const acc = g > 0 ? `${Math.round((st.correct / g) * 100)}%` : "—";
                      return `
                        <tr>
                          <td><strong>${G.escapeHtml(code === "GA" ? "General Aptitude (GA)" : "CS & Mathematics (CS)")}</strong></td>
                          <td class="num-col"><strong>${G.escapeHtml(st.score)} / ${G.escapeHtml(st.max_marks)}</strong></td>
                          <td class="num-col kpi-green">${G.escapeHtml(st.correct)}</td>
                          <td class="num-col kpi-red">${G.escapeHtml(st.incorrect)}</td>
                          <td class="num-col">${G.escapeHtml(st.unattempted)}</td>
                          <td class="num-col">${acc}</td>
                        </tr>
                      `;
                    })
                    .join("")}
                </tbody>
              </table>
            </div>
          </section>

          <section class="panel">
            <h2 class="nb-section-title" style="margin-bottom: 0.6rem;">Subject-Wise Accuracy</h2>
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Subject</th>
                    <th class="num-col">Marks</th>
                    <th class="num-col">C / W / U</th>
                    <th class="num-col">Acc</th>
                  </tr>
                </thead>
                <tbody>
                  ${subRows
                    .map((st) => {
                      const g = (st.correct || 0) + (st.incorrect || 0);
                      const acc = g > 0 ? `${Math.round((st.correct / g) * 100)}%` : "—";
                      return `
                        <tr>
                          <td>${G.escapeHtml(st.name)}</td>
                          <td class="num-col"><strong>${G.escapeHtml(st.score)} / ${G.escapeHtml(st.max_marks)}</strong></td>
                          <td class="num-col">${G.escapeHtml(st.correct)} / ${G.escapeHtml(st.incorrect)} / ${G.escapeHtml(st.unattempted)}</td>
                          <td class="num-col">${acc}</td>
                        </tr>
                      `;
                    })
                    .join("")}
                </tbody>
              </table>
            </div>
          </section>
        </div>

        <section class="panel review-filter-bar">
          <div class="review-pills" id="reviewFilterPills"></div>
          <div class="summary-actions">
            <button type="button" class="btn btn-secondary btn-sm" data-action="back-lobby">← Back to Mock Lobby</button>
            <button type="button" class="btn btn-primary btn-sm" data-action="retake-mock" data-mock-id="${G.escapeHtml(r.mock_id)}">Retake This Mock</button>
          </div>
        </section>

        <div id="reviewQuestionsList" class="questions-stack"></div>
      </div>
    `;

    renderReportReviewList();
  }

  function renderReportReviewList() {
    const r = state.lastReport;
    const pillsEl = document.getElementById("reviewFilterPills");
    const listEl = document.getElementById("reviewQuestionsList");
    if (!r || !listEl) return;

    const items = Array.isArray(r.breakdown) ? r.breakdown : [];
    const counts = {
      all: items.length,
      wrong: items.filter((b) => b.user_answer !== null && b.is_correct === false).length,
      unattempted: items.filter((b) => b.user_answer === null).length,
      correct: items.filter((b) => b.is_correct === true).length
    };

    if (pillsEl) {
      const defs = [
        { k: "all", label: `All (${counts.all})` },
        { k: "wrong", label: `Wrong (${counts.wrong})` },
        { k: "unattempted", label: `Unattempted (${counts.unattempted})` },
        { k: "correct", label: `Correct (${counts.correct})` }
      ];
      pillsEl.innerHTML = defs
        .map(
          (d) => `<button type="button" class="review-pill ${state.reviewFilter === d.k ? "active" : ""}" data-review-filter="${d.k}">${G.escapeHtml(d.label)}</button>`
        )
        .join("");
    }

    const filtered = items
      .map((item, idx) => ({ item, idx }))
      .filter(({ item }) => {
        if (state.reviewFilter === "wrong") return item.user_answer !== null && item.is_correct === false;
        if (state.reviewFilter === "unattempted") return item.user_answer === null;
        if (state.reviewFilter === "correct") return item.is_correct === true;
        return true;
      });

    if (!filtered.length) {
      listEl.innerHTML = `<div class="panel state-box">No questions in this filter bucket.</div>`;
      return;
    }

    listEl.innerHTML = filtered
      .map(({ item, idx }) => {
        const statusCls = item.is_correct === true ? "is-correct" : item.user_answer === null ? "" : item.needs_self_review ? "is-reviewed" : "is-wrong";
        const statusBadge = item.is_correct === true
          ? `<span class="badge badge-status-correct">Correct (+${G.escapeHtml(item.marks_earned)})</span>`
          : item.user_answer === null
            ? `<span class="badge badge-status-unattempted">Unattempted (0)</span>`
            : item.needs_self_review
              ? `<span class="badge badge-status-reviewed">Self-Review (0)</span>`
              : `<span class="badge badge-status-wrong">Wrong (${G.escapeHtml(item.marks_earned)})</span>`;

        const safeImages = (Array.isArray(item.images) ? item.images : []).filter(G.isSafeAssetUrl);
        const hasImages = safeImages.length > 0;
        const userAnsText = item.user_answer === null
          ? "—"
          : Array.isArray(item.user_answer)
            ? item.user_answer.join(", ")
            : String(item.user_answer);
        const correctAnsText = G.formatCorrectAnswerLabel(item);
        const isPractice = String(item.source_type || "").toLowerCase() === "practice";

        const optionsHtml = !hasImages && Array.isArray(item.options) && item.options.length
          ? `
            <ul class="md-ul">
              ${item.options.map((opt, i) => `<li><strong>${["A", "B", "C", "D"][i] || i + 1}.</strong> ${G.formatMarkdown(String(opt).replace(/^[A-Da-d]\)\s*/, ""))}</li>`).join("")}
            </ul>
          `
          : "";

        return `
          <article class="q-card ${statusCls}">
            <div class="q-card-header">
              <div class="q-card-badges">
                <span class="badge badge-ref">Q${idx + 1}</span>
                <span class="badge badge-mono">${G.escapeHtml(item.section_code)}</span>
                <span class="badge">${G.escapeHtml(item.subject_name || item.subject_id)}</span>
                <span class="badge ${isPractice ? "badge-source-practice" : "badge-source-pyq"}">${isPractice ? "Practice" : "PYQ"}</span>
                <span class="badge ${G.getTypeBadgeClass(item.type)}">${G.escapeHtml(item.type)}</span>
                ${statusBadge}
              </div>
              <div class="q-card-actions">
                <button type="button" class="btn btn-secondary btn-xs" data-action="ask-ai-review" data-q-id="${G.escapeHtml(item.id)}">Ask AI</button>
              </div>
            </div>

            <div class="q-card-body">
              ${hasImages
                ? `<div class="q-images-wrap">${safeImages.map((src, i) => `<div class="q-image-frame"><img src="${G.encodeSafeUrl(src)}" alt="Review Q${idx + 1} image ${i + 1}" loading="lazy" class="zoomable-img" data-zoom-src="${G.encodeSafeUrl(src)}" data-zoom-caption="${G.escapeHtml(`Review Q${idx + 1} — Image ${i + 1}`)}"><div class="q-image-hint">Click image to zoom</div></div>`).join("")}</div>`
                : `<div class="q-prompt-text">${item.question ? G.formatMarkdown(item.question) : ""}</div>${optionsHtml}`}

              <div class="review-answer-compare">
                <span>Your Answer: <strong class="badge-mono">${G.escapeHtml(userAnsText)}</strong></span>
                <span>Correct Answer: <strong class="answer-key-val">${G.escapeHtml(correctAnsText)}</strong></span>
                ${item.answer_raw && String(item.answer_raw).trim() !== correctAnsText
                  ? `<span>Raw: <strong class="badge-mono">${G.escapeHtml(item.answer_raw)}</strong></span>`
                  : ""}
                <span class="muted-text">Ref: ${G.escapeHtml(item.ref_code || item.id)}</span>
              </div>

              ${G.renderSolutionHtml(item)}
            </div>
          </article>
        `;
      })
      .join("");

    G.bindImageErrors(listEl);
    G.renderKaTeX(listEl);
  }
})();
