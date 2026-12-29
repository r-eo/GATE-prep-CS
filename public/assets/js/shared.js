/**
 * shared.js
 * Shared offline-first utilities for the GATE CS 2027 5-page workspace:
 * - XSS-safe escaping, DOMPurify sanitization, asset URL validation
 * - Markdown + KaTeX-protected formatter (tables, code fences, lists, 4-part derivations)
 * - localStorage progress (gate2027_progress_v2) & mock history (gate2027_mocks_v1)
 * - Tier / Priority metadata & question grading/formatting helpers
 * - Cached API fetchers
 * - Lightbox, Evaluation modal, and Grounded Gemini AI Mentor modal
 */

"use strict";

(function () {
  const API_BASE = "";
  const PROGRESS_KEY = "gate2027_progress_v2";
  const MOCKS_KEY = "gate2027_mocks_v1";
  const MOCK_ACTIVE_KEY = "gate2027_mock_active_v1";
  const NOTES_CHECKS_KEY = "gate2027_notes_checks_v1";

  const TIER_DEFS = [
    {
      key: "tier1",
      label: "Tier 1 — Top Priority Scoring Subjects",
      shortLabel: "Tier 1 — Top Priority",
      subtitle: "Master deeply: Notes + all Chapter PYQs + Practice Drills",
      codes: ["DM", "GA", "PDS", "DBMS", "CN"]
    },
    {
      key: "tier2",
      label: "Tier 2 — Core Subjects",
      shortLabel: "Tier 2 — Core",
      subtitle: "Solid conceptual coverage and steady PYQ + drill accuracy",
      codes: ["ALGO", "OS", "EM", "TOC", "CD"]
    },
    {
      key: "high_yield",
      label: "Tier 3 — High-Yield Only",
      shortLabel: "Tier 3 — High-Yield Only",
      subtitle: "Focus: PYQs + Top 5 Patterns",
      codes: ["COA", "DL"]
    }
  ];

  const TIER_BY_SUBJECT_ID = {
    discrete_mathematics: "tier1",
    general_aptitude: "tier1",
    programming_data_structures: "tier1",
    databases: "tier1",
    computer_networks: "tier1",
    algorithms: "tier2",
    operating_systems: "tier2",
    engineering_mathematics: "tier2",
    theory_of_computation: "tier2",
    compiler_design: "tier2",
    computer_organization: "high_yield",
    digital_logic: "high_yield"
  };

  const SUBJECT_ORDER = [
    "discrete_mathematics",
    "general_aptitude",
    "programming_data_structures",
    "databases",
    "computer_networks",
    "algorithms",
    "operating_systems",
    "engineering_mathematics",
    "theory_of_computation",
    "compiler_design",
    "computer_organization",
    "digital_logic"
  ];

  const HIGH_YIELD_IDS = new Set(["computer_organization", "digital_logic"]);

  const caches = {
    subjects: null,
    filters: new Map(),
    questions: new Map(),
    notebook: new Map(),
    notes: new Map()
  };

  const modalState = {
    lightboxZoom: 0,
    activeQuestionContext: null,
    activeChapterContext: null,
    getActiveSubject: () => ""
  };

  /* ------------------------------------------------------------------------
     Safety & Sanitization
     ------------------------------------------------------------------------ */
  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function sanitizeUntrustedHtml(html) {
    const raw = String(html ?? "");
    if (window.DOMPurify && typeof window.DOMPurify.sanitize === "function") {
      return window.DOMPurify.sanitize(raw, {
        FORBID_TAGS: ["script", "style", "iframe", "object", "embed", "form", "input", "button", "img"],
        FORBID_ATTR: [
          "onerror",
          "onload",
          "onclick",
          "onmouseover",
          "onfocus",
          "onblur",
          "onchange",
          "onkeydown",
          "onkeyup",
          "oninput",
          "onsubmit"
        ]
      });
    }
    return escapeHtml(raw);
  }

  function isSafeAssetUrl(url) {
    if (typeof url !== "string") return false;
    const trimmed = url.trim();
    if (!trimmed || /[\r\n\\]/.test(trimmed) || trimmed.includes("..")) return false;
    if (trimmed.startsWith("//") || /^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(trimmed)) return false;
    return trimmed.startsWith("/assets/") || trimmed.startsWith("assets/") || trimmed.startsWith("/");
  }

  function encodeSafeUrl(url) {
    return escapeHtml(String(url ?? "").trim());
  }

  /* ------------------------------------------------------------------------
     Markdown + LaTeX Protection Formatter
     ------------------------------------------------------------------------ */
  function formatMarkdown(text) {
    if (text === null || text === undefined || text === "") return "";
    const mathTokens = [];
    const codeTokens = [];

    let protectedText = String(text).replace(/```([a-zA-Z0-9_-]*)\r?\n([\s\S]*?)```/g, (_, lang, code) => {
      const placeholder = `___CODE_BLOCK_${codeTokens.length}___`;
      const cls = lang ? ` class="language-${escapeHtml(lang)}"` : "";
      codeTokens.push(`<pre class="md-pre"><code${cls}>${escapeHtml(code)}</code></pre>`);
      return `\n${placeholder}\n`;
    });

    protectedText = protectedText
      .replace(/\$\$([\s\S]*?)\$\$/g, (match) => {
        const placeholder = `___KATEX_BLOCK_${mathTokens.length}___`;
        mathTokens.push(match);
        return placeholder;
      })
      .replace(/\\\[([\s\S]*?)\\\]/g, (match) => {
        const placeholder = `___KATEX_BLOCK_${mathTokens.length}___`;
        mathTokens.push(match);
        return placeholder;
      })
      .replace(/\$([^$\n\r]+?)\$/g, (match) => {
        const placeholder = `___KATEX_INLINE_${mathTokens.length}___`;
        mathTokens.push(match);
        return placeholder;
      })
      .replace(/\\\(([\s\S]*?)\\\)/g, (match) => {
        const placeholder = `___KATEX_INLINE_${mathTokens.length}___`;
        mathTokens.push(match);
        return placeholder;
      });

    protectedText = escapeHtml(protectedText);

    function parseTables(srcText) {
      const rawLines = srcText.split("\n");
      const outLines = [];
      let inTable = false;
      let tableLines = [];

      const isTableLine = (line) => {
        const trimmed = line.trim();
        return (trimmed.startsWith("|") || trimmed.includes("|")) && trimmed.length > 2;
      };

      const isDividerLine = (line) => {
        const trimmed = line.trim();
        return /^[|:\s\-]+$/.test(trimmed) && trimmed.includes("-") && trimmed.includes("|");
      };

      const splitRow = (line) => {
        let trimmed = line.trim();
        if (trimmed.startsWith("|")) trimmed = trimmed.slice(1);
        if (trimmed.endsWith("|")) trimmed = trimmed.slice(0, -1);
        return trimmed.split("|").map((c) => c.trim());
      };

      const renderTable = (tLines) => {
        if (tLines.length < 2) return tLines.join("\n");
        let dividerIndex = -1;
        for (let i = 1; i < tLines.length; i++) {
          if (isDividerLine(tLines[i])) {
            dividerIndex = i;
            break;
          }
        }
        if (dividerIndex === -1) return tLines.join("\n");

        const headerCells = splitRow(tLines[0]);
        const rows = [];
        for (let i = dividerIndex + 1; i < tLines.length; i++) {
          if (!isTableLine(tLines[i])) continue;
          const cells = splitRow(tLines[i]);
          if (cells.length) rows.push(cells);
        }

        return (
          `<div class="table-wrap"><table class="md-table"><thead><tr>` +
          headerCells.map((c) => `<th>${c}</th>`).join("") +
          `</tr></thead><tbody>` +
          rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("") +
          `</tbody></table></div>`
        );
      };

      for (let i = 0; i < rawLines.length; i++) {
        if (isTableLine(rawLines[i])) {
          inTable = true;
          tableLines.push(rawLines[i]);
        } else {
          if (inTable) {
            outLines.push(renderTable(tableLines));
            tableLines = [];
            inTable = false;
          }
          outLines.push(rawLines[i]);
        }
      }
      if (inTable) outLines.push(renderTable(tableLines));
      return outLines.join("\n");
    }

    let formatted = parseTables(protectedText)
      .replace(/^#### (.*$)/gm, '<h5 class="md-h5">$1</h5>')
      .replace(/^### (.*$)/gm, '<h4 class="md-h4">$1</h4>')
      .replace(/^## (.*$)/gm, '<h3 class="md-h3">$1</h3>')
      .replace(/^# (.*$)/gm, '<h2 class="md-h2">$1</h2>')
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\*([^\*\n]+?)\*/g, "<em>$1</em>")
      .replace(/`([^`]+)`/g, '<code class="md-code">$1</code>');

    const lines = formatted.split("\n");
    const out = [];
    let inUl = false;
    let inOl = false;

    const closeLists = () => {
      if (inUl) {
        out.push("</ul>");
        inUl = false;
      }
      if (inOl) {
        out.push("</ol>");
        inOl = false;
      }
    };

    for (let i = 0; i < lines.length; i++) {
      const trimmed = lines[i].trim();
      if (
        /^___CODE_BLOCK_\d+___$/.test(trimmed) ||
        trimmed.startsWith("<div") ||
        trimmed.startsWith("</div") ||
        trimmed.startsWith("<table") ||
        trimmed.startsWith("</table") ||
        trimmed.startsWith("<pre") ||
        trimmed.startsWith("</pre") ||
        trimmed.startsWith("<h")
      ) {
        closeLists();
        out.push(trimmed);
      } else if (/^[•\-*]\s+/.test(trimmed)) {
        if (inOl) {
          out.push("</ol>");
          inOl = false;
        }
        if (!inUl) {
          out.push('<ul class="md-ul">');
          inUl = true;
        }
        out.push(`<li>${trimmed.replace(/^[•\-*]\s+/, "")}</li>`);
      } else if (/^\d+\.\s+/.test(trimmed)) {
        if (inUl) {
          out.push("</ul>");
          inUl = false;
        }
        if (!inOl) {
          out.push('<ol class="md-ol">');
          inOl = true;
        }
        out.push(`<li>${trimmed.replace(/^\d+\.\s+/, "")}</li>`);
      } else if (trimmed === "") {
        closeLists();
      } else {
        closeLists();
        out.push(`<p class="md-p">${trimmed}</p>`);
      }
    }
    closeLists();

    let result = out.join("\n");
    for (let i = 0; i < mathTokens.length; i++) {
      const safeMath = escapeHtml(mathTokens[i]);
      result = result.split(`___KATEX_BLOCK_${i}___`).join(safeMath);
      result = result.split(`___KATEX_INLINE_${i}___`).join(safeMath);
    }
    for (let i = 0; i < codeTokens.length; i++) {
      result = result.split(`___CODE_BLOCK_${i}___`).join(codeTokens[i]);
    }

    return sanitizeUntrustedHtml(result);
  }

  /* ------------------------------------------------------------------------
     Offline KaTeX Rendering
     ------------------------------------------------------------------------ */
  function renderKaTeX(container) {
    const target = container || document.body;
    let attempts = 0;
    function doRender() {
      if (window.renderMathInElement) {
        try {
          window.renderMathInElement(target, {
            delimiters: [
              { left: "$$", right: "$$", display: true },
              { left: "$", right: "$", display: false },
              { left: "\\[", right: "\\]", display: true },
              { left: "\\(", right: "\\)", display: false }
            ],
            throwOnError: false,
            errorColor: "#b91c1c",
            ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code"]
          });
        } catch (err) {
          console.warn("KaTeX render error:", err);
        }
      } else if (attempts < 30) {
        attempts++;
        setTimeout(doRender, 75);
      }
    }
    doRender();
  }

  /* ------------------------------------------------------------------------
     localStorage Helpers (Progress, Mocks, Notes Checklist)
     ------------------------------------------------------------------------ */
  function safeReadJson(key, fallback) {
    try {
      const raw = window.localStorage.getItem(key);
      if (!raw) return fallback;
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed === "object" ? parsed : fallback;
    } catch (err) {
      console.warn(`Could not read localStorage key ${key}:`, err);
      return fallback;
    }
  }

  function safeWriteJson(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (err) {
      console.warn(`Could not persist localStorage key ${key}:`, err);
    }
  }

  function loadProgress() {
    const parsed = safeReadJson(PROGRESS_KEY, {});
    return !Array.isArray(parsed) ? parsed : {};
  }

  function saveProgress(progress) {
    safeWriteJson(PROGRESS_KEY, progress);
  }

  function isAttemptStatus(status) {
    return status === "correct" || status === "wrong" || status === "reviewed";
  }

  function summarizeEntries(entries) {
    let attempted = 0;
    let correct = 0;
    let wrong = 0;
    let reviewed = 0;
    let bookmarked = 0;

    entries.forEach((entry) => {
      if (!entry) return;
      if (entry.bookmarked) bookmarked++;
      if (entry.status === "correct") {
        attempted++;
        correct++;
      } else if (entry.status === "wrong") {
        attempted++;
        wrong++;
      } else if (entry.status === "reviewed") {
        attempted++;
        reviewed++;
      }
    });

    const graded = correct + wrong;
    const accuracy = graded > 0 ? `${Math.round((correct / graded) * 100)}%` : "—";
    return { attempted, correct, wrong, reviewed, bookmarked, graded, accuracy };
  }

  function summarizeQuestionSet(questions, progress) {
    let attempted = 0;
    let correct = 0;
    let wrong = 0;
    let reviewed = 0;
    let bookmarked = 0;

    questions.forEach((q) => {
      const entry = progress[q.id];
      if (!entry) return;
      if (entry.bookmarked) bookmarked++;
      if (entry.status === "correct") {
        attempted++;
        correct++;
      } else if (entry.status === "wrong") {
        attempted++;
        wrong++;
      } else if (entry.status === "reviewed") {
        attempted++;
        reviewed++;
      }
    });

    const graded = correct + wrong;
    const accuracy = graded > 0 ? `${Math.round((correct / graded) * 100)}%` : "—";
    return { total: questions.length, attempted, correct, wrong, reviewed, bookmarked, graded, accuracy };
  }

  function loadMockHistory() {
    const parsed = safeReadJson(MOCKS_KEY, {});
    return !Array.isArray(parsed) ? parsed : {};
  }

  function saveMockAttempt(mockId, summary) {
    const history = loadMockHistory();
    const existing = history[mockId] && typeof history[mockId] === "object" ? history[mockId] : { attempts: [] };
    const attempts = Array.isArray(existing.attempts) ? existing.attempts.slice(-19) : [];
    const score = Number(summary.total_score ?? 0);
    const maxMarks = Number(summary.max_marks ?? 100);
    const pct = Number(summary.percentage ?? (maxMarks > 0 ? (score / maxMarks) * 100 : 0));

    const record = {
      total_score: Math.round(score * 100) / 100,
      max_marks: maxMarks,
      percentage: Math.round(pct * 100) / 100,
      correct: Number(summary.correct ?? 0),
      incorrect: Number(summary.incorrect ?? 0),
      unattempted: Number(summary.unattempted ?? 0),
      attempted: Number(summary.attempted ?? 0),
      time_taken_sec: Number(summary.time_taken_sec ?? 0),
      submitted_at: new Date().toISOString()
    };
    attempts.push(record);

    const bestScore = existing.best_score !== undefined
      ? Math.max(Number(existing.best_score), record.total_score)
      : record.total_score;
    const bestPct = existing.best_percentage !== undefined
      ? Math.max(Number(existing.best_percentage), record.percentage)
      : record.percentage;

    history[mockId] = {
      mock_id: mockId,
      title: summary.title || existing.title || mockId,
      best_score: Math.round(bestScore * 100) / 100,
      max_marks: maxMarks,
      best_percentage: Math.round(bestPct * 100) / 100,
      last_score: record.total_score,
      last_submitted_at: record.submitted_at,
      attempt_count: (Number(existing.attempt_count) || 0) + 1,
      attempts
    };
    safeWriteJson(MOCKS_KEY, history);
    return history[mockId];
  }

  function loadActiveMockSession() {
    const parsed = safeReadJson(MOCK_ACTIVE_KEY, null);
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : null;
  }

  function saveActiveMockSession(session) {
    if (!session) {
      try {
        window.localStorage.removeItem(MOCK_ACTIVE_KEY);
      } catch (err) {
        console.warn("Could not clear active mock session:", err);
      }
      return;
    }
    safeWriteJson(MOCK_ACTIVE_KEY, session);
  }

  function loadNotesChecks() {
    const parsed = safeReadJson(NOTES_CHECKS_KEY, {});
    return !Array.isArray(parsed) ? parsed : {};
  }

  function saveNotesChecks(checks) {
    safeWriteJson(NOTES_CHECKS_KEY, checks);
  }

  /* ------------------------------------------------------------------------
     Tier / Priority & Subject Helpers
     ------------------------------------------------------------------------ */
  function getTierKey(subject) {
    const rawTier = String(subject?.tier ?? "").toLowerCase().trim();
    if (rawTier === "tier1" || rawTier === "tier_1" || rawTier === "1") return "tier1";
    if (rawTier === "tier2" || rawTier === "tier_2" || rawTier === "2") return "tier2";
    if (rawTier === "high_yield" || rawTier === "tier3" || rawTier === "tier_3" || rawTier === "3") return "high_yield";
    const id = typeof subject === "string" ? subject : subject?.id || subject?.subject_id || "";
    return TIER_BY_SUBJECT_ID[id] || "tier2";
  }

  function getTierMeta(subjectOrKey) {
    const key = typeof subjectOrKey === "string" && TIER_DEFS.some((t) => t.key === subjectOrKey)
      ? subjectOrKey
      : getTierKey(subjectOrKey);
    return TIER_DEFS.find((t) => t.key === key) || TIER_DEFS[1];
  }

  function isHighYieldSubject(subjectOrId) {
    const id = typeof subjectOrId === "string" ? subjectOrId : subjectOrId?.id || subjectOrId?.subject_id || "";
    if (HIGH_YIELD_IDS.has(id)) return true;
    if (typeof subjectOrId === "object" && subjectOrId) {
      return getTierKey(subjectOrId) === "high_yield";
    }
    return false;
  }

  function getSubjectSortRank(subjectId) {
    const idx = SUBJECT_ORDER.indexOf(subjectId);
    return idx >= 0 ? idx : 99;
  }

  /* ------------------------------------------------------------------------
     Question Helpers (MCQ / MSQ / NAT-range / SUBJ)
     ------------------------------------------------------------------------ */
  function normalizeChoiceToken(val) {
    return String(val ?? "").trim().toUpperCase().replace(/[^A-Z0-9]/g, "");
  }

  function parseChoiceSet(val) {
    if (Array.isArray(val)) {
      return [...new Set(val.map(normalizeChoiceToken).filter(Boolean))].sort();
    }
    const str = String(val ?? "").trim().toUpperCase();
    if (!str) return [];
    if (str.includes(",") || str.includes(";") || /\s/.test(str)) {
      return [...new Set(str.split(/[,;\s]+/).map(normalizeChoiceToken).filter(Boolean))].sort();
    }
    if (/^[A-D]+$/.test(str) && str.length > 1) {
      return [...new Set(str.split(""))].sort();
    }
    const single = normalizeChoiceToken(str);
    return single ? [single] : [];
  }

  function getSingleCorrectAnswer(q) {
    if (Array.isArray(q.correct_answer)) {
      return normalizeChoiceToken(q.correct_answer[0] ?? "");
    }
    const raw = q.correct_answer ?? q.answer_raw ?? "";
    return normalizeChoiceToken(raw);
  }

  function evaluateNAT(q, rawInput) {
    const cleaned = String(rawInput ?? "").trim();
    if (!cleaned) return { valid: false, isCorrect: false };
    const val = Number(cleaned);
    if (!Number.isFinite(val)) return { valid: false, isCorrect: false };

    const hasMin = q.answer_min !== null && q.answer_min !== undefined && q.answer_min !== "";
    const hasMax = q.answer_max !== null && q.answer_max !== undefined && q.answer_max !== "";
    if (hasMin && hasMax) {
      const min = Number(q.answer_min);
      const max = Number(q.answer_max);
      if (Number.isFinite(min) && Number.isFinite(max)) {
        const tol = min === max && Number.isFinite(Number(q.tolerance)) ? Math.max(0, Number(q.tolerance)) : 1e-6;
        return { valid: true, isCorrect: val >= min - tol && val <= max + tol, value: val };
      }
    }

    const target = parseFloat(String(q.correct_answer ?? q.answer_raw ?? "").trim());
    const tol = Number.isFinite(Number(q.tolerance)) ? Math.max(0, Number(q.tolerance)) : 0.05;
    if (!Number.isFinite(target)) {
      return { valid: true, isCorrect: false, value: val };
    }
    return { valid: true, isCorrect: Math.abs(val - target) <= tol, value: val };
  }

  function formatNATExpected(q) {
    const hasMin = q.answer_min !== null && q.answer_min !== undefined && q.answer_min !== "";
    const hasMax = q.answer_max !== null && q.answer_max !== undefined && q.answer_max !== "";
    if (hasMin && hasMax) {
      return String(q.answer_min) === String(q.answer_max)
        ? `${q.answer_min}`
        : `${q.answer_min} to ${q.answer_max}`;
    }
    if (q.answer_raw !== undefined && q.answer_raw !== null && String(q.answer_raw).trim() !== "") {
      return String(q.answer_raw).trim();
    }
    if (q.correct_answer !== undefined && q.correct_answer !== null && String(q.correct_answer).trim() !== "") {
      return String(q.correct_answer).trim();
    }
    return "See source";
  }

  function formatCorrectAnswerLabel(q) {
    const qType = String(q.type || "").toUpperCase();
    if (qType === "NAT") return formatNATExpected(q);
    if (qType === "MSQ") {
      const set = parseChoiceSet(q.correct_answer ?? q.answer_raw);
      return set.length ? set.join(", ") : String(q.answer_raw || "See source");
    }
    if (qType === "SUBJ") {
      return String(q.answer_raw || q.correct_answer || "Subjective / Self-review");
    }
    const single = getSingleCorrectAnswer(q);
    return single || String(q.answer_raw || "See source");
  }

  function getTypeBadgeClass(qType) {
    const t = String(qType || "").toUpperCase();
    if (t === "MCQ") return "badge-type-mcq";
    if (t === "MSQ") return "badge-type-msq";
    if (t === "NAT") return "badge-type-nat";
    return "badge-type-subj";
  }

  function getDiffBadgeClass(diff) {
    const d = String(diff || "").toLowerCase();
    if (d === "easy") return "badge-diff-easy";
    if (d === "hard") return "badge-diff-hard";
    return "badge-diff-normal";
  }

  function formatSourceText(q) {
    const parts = [];
    if (q.source_pdf) parts.push(String(q.source_pdf));
    if (q.source_page !== undefined && q.source_page !== null && String(q.source_page).trim() !== "") {
      parts.push(`p. ${q.source_page}`);
    }
    if (!parts.length && q.textbook_ref) parts.push(String(q.textbook_ref));
    return parts.length ? parts.join(" · ") : "Source reference not listed";
  }

  function renderSolutionHtml(q) {
    if (!q) return "";
    const parts = [];

    // Support structured 4-part worked derivations if provided as an object
    const solObj = q.solution_parts && typeof q.solution_parts === "object" ? q.solution_parts : null;
    if (solObj) {
      const sections = [
        { key: "concept", label: "1. Concept / Formula Used", cls: "sol-part-concept" },
        { key: "derivation", label: "2. Step-by-Step Derivation", cls: "sol-part-steps" },
        { key: "trap", label: "3. Common Trap / Edge Case", cls: "sol-part-trap" },
        { key: "shortcut", label: "4. Exam Shortcut / Verification", cls: "sol-part-shortcut" }
      ];
      sections.forEach((sec) => {
        if (solObj[sec.key]) {
          parts.push(`
            <div class="sol-part ${sec.cls}">
              <div class="sol-part-title">${escapeHtml(sec.label)}</div>
              <div class="sol-part-body">${formatMarkdown(solObj[sec.key])}</div>
            </div>
          `);
        }
      });
    } else if (q.detailed_solution) {
      parts.push(`<div class="answer-solution-block">${formatMarkdown(q.detailed_solution)}</div>`);
    }

    if (q.pitfall_warning && (!solObj || !solObj.trap)) {
      parts.push(`
        <div class="sol-part sol-part-trap">
          <div class="sol-part-title">Common Pitfall</div>
          <div class="sol-part-body">${formatMarkdown(q.pitfall_warning)}</div>
        </div>
      `);
    }

    return parts.join("");
  }

  function bindImageErrors(root, onErrorExtra) {
    if (!root) return;
    root.querySelectorAll("img[data-zoom-src], img.zoomable-img").forEach((img) => {
      if (img.dataset.errBound === "true") return;
      img.dataset.errBound = "true";
      img.addEventListener("error", () => {
        const frame = img.closest(".q-image-frame, .study-page-figure, .mock-image-frame");
        if (frame && !frame.querySelector(".q-image-error")) {
          const notice = document.createElement("div");
          notice.className = "q-image-error";
          notice.textContent = "Image could not be loaded.";
          frame.appendChild(notice);
        }
        if (typeof onErrorExtra === "function") onErrorExtra(img);
      });
    });
  }

  /* ------------------------------------------------------------------------
     API Fetchers (Cached)
     ------------------------------------------------------------------------ */
  async function fetchJson(url, options) {
    const res = await fetch(url, options);
    if (!res.ok) {
      let detail = `HTTP ${res.status} for ${url}`;
      try {
        const errBody = await res.json();
        if (errBody && errBody.detail) {
          detail = typeof errBody.detail === "string" ? errBody.detail : JSON.stringify(errBody.detail);
        }
      } catch (_) {
        // Keep HTTP status message
      }
      const error = new Error(detail);
      error.status = res.status;
      throw error;
    }
    return res.json();
  }

  async function fetchSubjects() {
    if (caches.subjects) return caches.subjects;
    const data = await fetchJson(`${API_BASE}/api/subjects`);
    caches.subjects = data;
    return data;
  }

  async function fetchFilters(subId, source = "pyq") {
    const key = `${subId}::${source || "all"}`;
    if (caches.filters.has(key)) return caches.filters.get(key);
    const qs = source ? `?source=${encodeURIComponent(source)}` : "";
    const data = await fetchJson(`${API_BASE}/api/filters/${encodeURIComponent(subId)}${qs}`);
    caches.filters.set(key, data);
    return data;
  }

  async function fetchAllSubjectQuestions(subId, source = "pyq") {
    const key = `${subId}::${source || "all"}`;
    if (caches.questions.has(key)) return caches.questions.get(key);

    const pageSize = 2000;
    let page = 1;
    let all = [];
    let totalAvailable = Infinity;

    while (all.length < totalAvailable) {
      const sourceParam = source ? `&source=${encodeURIComponent(source)}` : "";
      const data = await fetchJson(
        `${API_BASE}/api/questions/${encodeURIComponent(subId)}?page=${page}&limit=${pageSize}${sourceParam}`
      );
      const batch = Array.isArray(data.questions) ? data.questions : [];
      totalAvailable = Number.isFinite(Number(data.total_available)) ? Number(data.total_available) : batch.length;
      all = all.concat(batch);
      if (batch.length === 0 || batch.length < pageSize) break;
      page++;
    }

    caches.questions.set(key, all);
    return all;
  }

  async function fetchNotebook(subId) {
    if (caches.notebook.has(subId)) return caches.notebook.get(subId);
    const data = await fetchJson(`${API_BASE}/api/notebook/${encodeURIComponent(subId)}`);
    caches.notebook.set(subId, data);
    return data;
  }

  async function fetchNotesIndex() {
    if (caches.notesIndex) return caches.notesIndex;
    const data = await fetchJson(`${API_BASE}/api/notes-index`);
    caches.notesIndex = data;
    return data;
  }

  async function fetchNotesModules(subId) {
    if (!caches.notesModules) caches.notesModules = new Map();
    if (caches.notesModules.has(subId)) return caches.notesModules.get(subId);
    const data = await fetchJson(`${API_BASE}/api/notes-modules/${encodeURIComponent(subId)}`);
    caches.notesModules.set(subId, data);
    return data;
  }

  async function fetchNotesModule(subId, modId) {
    if (!caches.notesModule) caches.notesModule = new Map();
    const key = `${subId}::${modId}`;
    if (caches.notesModule.has(key)) return caches.notesModule.get(key);
    const data = await fetchJson(`${API_BASE}/api/notes-modules/${encodeURIComponent(subId)}/${encodeURIComponent(modId)}`);
    caches.notesModule.set(key, data);
    return data;
  }

  async function fetchOriginalNotes(subId) {
    if (caches.notes.has(subId)) return caches.notes.get(subId);
    const data = await fetchJson(`${API_BASE}/api/notes/${encodeURIComponent(subId)}`);
    caches.notes.set(subId, data);
    return data;
  }

  function updateUrlParams(updates) {
    const url = new URL(window.location.href);
    Object.entries(updates).forEach(([key, val]) => {
      if (
        val === undefined ||
        val === null ||
        val === "" ||
        (key === "page" && Number(val) === 1) ||
        (key === "limit" && Number(val) === 25)
      ) {
        url.searchParams.delete(key);
      } else {
        url.searchParams.set(key, String(val));
      }
    });
    window.history.replaceState({}, "", url.toString());
  }

  /* ------------------------------------------------------------------------
     Modals: Lightbox, Evaluation, Gemini AI Mentor
     ------------------------------------------------------------------------ */
  function initSharedModals(opts) {
    if (opts && typeof opts.getActiveSubject === "function") {
      modalState.getActiveSubject = opts.getActiveSubject;
    }
    setupLightbox();
    setupEvalModal();
    setupAIMentorModal();
    setupGlobalKeyHandlers();
  }

  function setupLightbox() {
    const overlay = document.getElementById("lightboxOverlay");
    const closeBtn = document.getElementById("lightboxClose");
    const zoomInBtn = document.getElementById("lightboxZoomIn");
    const zoomOutBtn = document.getElementById("lightboxZoomOut");
    const zoomFitBtn = document.getElementById("lightboxZoomFit");
    const stage = document.getElementById("lightboxStage");
    if (!overlay) return;

    if (closeBtn) closeBtn.addEventListener("click", closeLightbox);
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay || e.target === stage) closeLightbox();
    });
    if (zoomInBtn) {
      zoomInBtn.addEventListener("click", () =>
        applyLightboxZoom(modalState.lightboxZoom === 0 ? 1.25 : Math.min(3, modalState.lightboxZoom + 0.35))
      );
    }
    if (zoomOutBtn) {
      zoomOutBtn.addEventListener("click", () =>
        applyLightboxZoom(modalState.lightboxZoom <= 1 ? 0 : Math.max(0.75, modalState.lightboxZoom - 0.35))
      );
    }
    if (zoomFitBtn) zoomFitBtn.addEventListener("click", () => applyLightboxZoom(0));
  }

  function applyLightboxZoom(zoom) {
    const img = document.getElementById("lightboxImg");
    const stage = document.getElementById("lightboxStage");
    if (!img || !stage) return;

    modalState.lightboxZoom = zoom;
    if (zoom <= 0) {
      stage.classList.remove("is-zoomed");
      img.style.width = "";
    } else {
      stage.classList.add("is-zoomed");
      const natural = img.naturalWidth || 900;
      img.style.width = `${Math.round(natural * zoom)}px`;
    }
  }

  function openLightbox(src, caption) {
    if (!isSafeAssetUrl(src)) return;
    const overlay = document.getElementById("lightboxOverlay");
    const img = document.getElementById("lightboxImg");
    const cap = document.getElementById("lightboxCaption");
    if (!overlay || !img) return;

    img.src = src;
    img.alt = caption || "Zoomed preview";
    if (cap) cap.textContent = caption || "Image Preview";
    applyLightboxZoom(0);
    overlay.classList.add("active");
    overlay.setAttribute("aria-hidden", "false");
  }

  function closeLightbox() {
    const overlay = document.getElementById("lightboxOverlay");
    const img = document.getElementById("lightboxImg");
    if (!overlay) return;
    overlay.classList.remove("active");
    overlay.setAttribute("aria-hidden", "true");
    if (img) img.src = "";
  }

  function closeModal(overlay) {
    if (!overlay) return;
    overlay.classList.remove("active");
    overlay.setAttribute("aria-hidden", "true");
  }

  function setupEvalModal() {
    const overlay = document.getElementById("evalModalOverlay");
    const closeBtn = document.getElementById("evalModalClose");
    if (!overlay) return;
    if (closeBtn) closeBtn.addEventListener("click", () => closeModal(overlay));
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) closeModal(overlay);
    });
  }

  function showEvalModal(res, subtitle) {
    const overlay = document.getElementById("evalModalOverlay");
    const content = document.getElementById("evalModalContent");
    if (!overlay || !content) return;

    const selfReviewCount = Array.isArray(res.breakdown)
      ? res.breakdown.filter((b) => b.needs_self_review).length
      : 0;

    content.innerHTML = `
      <div class="eval-score-head">
        ${subtitle ? `<div class="muted-text">${escapeHtml(subtitle)}</div>` : ""}
        <div class="eval-score-num">${escapeHtml(res.total_score ?? 0)} / ${escapeHtml(res.max_marks ?? 0)}</div>
        <div class="muted-text">Accuracy: <strong>${escapeHtml(res.percentage ?? 0)}%</strong> · Attempted: ${escapeHtml(res.attempted ?? 0)} of ${escapeHtml(res.total_questions ?? 0)}</div>
      </div>
      <div class="eval-grid">
        <div class="kpi-card">
          <span class="kpi-label">Correct</span>
          <span class="kpi-value kpi-green">${escapeHtml(res.correct ?? 0)}</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Incorrect</span>
          <span class="kpi-value kpi-red">${escapeHtml(res.incorrect ?? 0)}</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Unattempted</span>
          <span class="kpi-value">${escapeHtml(res.unattempted ?? 0)}</span>
        </div>
        ${selfReviewCount > 0 ? `
          <div class="kpi-card">
            <span class="kpi-label">Self-Review</span>
            <span class="kpi-value kpi-blue">${selfReviewCount}</span>
          </div>
        ` : ""}
      </div>
    `;

    overlay.classList.add("active");
    overlay.setAttribute("aria-hidden", "false");
  }

  function setupAIMentorModal() {
    const overlay = document.getElementById("aiModalOverlay");
    const closeBtn = document.getElementById("aiModalClose");
    const sendBtn = document.getElementById("aiSendBtn");
    const input = document.getElementById("aiQueryInput");
    if (!overlay) return;

    if (closeBtn) closeBtn.addEventListener("click", () => closeModal(overlay));
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) closeModal(overlay);
    });
    if (sendBtn) sendBtn.addEventListener("click", triggerAISearch);
    if (input) {
      input.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          triggerAISearch();
        }
      });
    }
  }

  const AI_HISTORY_KEY = "gate2027_ai_history_v1";
  const MAX_SAVED_AI_PER_KEY = 20;

  function loadAllAIHistory() {
    try {
      const raw = localStorage.getItem(AI_HISTORY_KEY);
      if (!raw) return {};
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : {};
    } catch {
      return {};
    }
  }

  function saveAllAIHistory(map) {
    try {
      localStorage.setItem(AI_HISTORY_KEY, JSON.stringify(map));
    } catch (err) {
      console.warn("Could not persist AI history to localStorage:", err);
    }
  }

  function getActiveAIContextKey() {
    if (modalState.activeQuestionContext && modalState.activeQuestionContext.id) {
      return `q:${modalState.activeQuestionContext.id}`;
    }
    const ch = modalState.activeChapterContext;
    if (ch) {
      const sub = ch.subject_id || modalState.getActiveSubject() || "general";
      const id = ch.chapter_id || ch.title || "overview";
      return `ch:${sub}:${id}`;
    }
    return null;
  }

  function getSavedAIEntries(ctxKey) {
    if (!ctxKey) return [];
    const all = loadAllAIHistory();
    const list = all[ctxKey];
    return Array.isArray(list) ? list : [];
  }

  function appendSavedAIEntry(ctxKey, entry) {
    if (!ctxKey) return;
    const all = loadAllAIHistory();
    const list = Array.isArray(all[ctxKey]) ? all[ctxKey] : [];
    list.push(entry);
    all[ctxKey] = list.slice(-MAX_SAVED_AI_PER_KEY);
    saveAllAIHistory(all);
  }

  function clearSavedAIEntries(ctxKey) {
    if (!ctxKey) return;
    const all = loadAllAIHistory();
    delete all[ctxKey];
    saveAllAIHistory(all);
  }

  function formatSavedTimestamp(iso) {
    if (!iso) return "";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "";
    return d.toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      hour: "numeric",
      minute: "2-digit"
    });
  }

  function renderSavedAIHistory(body, ctxKey) {
    const entries = getSavedAIEntries(ctxKey);
    const bar = document.createElement("div");
    bar.className = "ai-history-bar";
    bar.id = "aiHistoryBar";
    if (!entries.length) {
      bar.hidden = true;
      body.appendChild(bar);
      return;
    }

    bar.innerHTML = `
      <span class="ai-history-label">${entries.length} saved answer${entries.length === 1 ? "" : "s"} (kept locally)</span>
      <button type="button" class="btn btn-outline btn-xs" id="aiClearHistoryBtn">Clear saved</button>
    `;
    body.appendChild(bar);
    const clearBtn = bar.querySelector("#aiClearHistoryBtn");
    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        clearSavedAIEntries(ctxKey);
        body.querySelectorAll(".ai-saved-turn").forEach((el) => el.remove());
        bar.hidden = true;
      });
    }

    entries.forEach((entry) => {
      renderAIResponse(entry, { query: entry.query, savedAt: entry.saved_at, scroll: false });
    });
    body.scrollTop = body.scrollHeight;
  }

  function openAITutorForQuestion(q, fallbackSubject) {
    modalState.activeQuestionContext = q;
    modalState.activeChapterContext = {
      subject_id: q.subject_id || fallbackSubject || modalState.getActiveSubject(),
      chapter_id: q.chapter_id || null,
      title: q.chapter || ""
    };

    const overlay = document.getElementById("aiModalOverlay");
    const title = document.getElementById("aiModalTitle");
    const body = document.getElementById("aiModalBody");
    const input = document.getElementById("aiQueryInput");
    if (!overlay || !body) return;

    const refLabel = q.ref_code || q.id;
    const ctxKey = getActiveAIContextKey();
    if (title) title.textContent = `Gemini AI Tutor — Q ${refLabel}`;
    body.innerHTML = sanitizeUntrustedHtml(`
      <div class="ai-context-box">
        <div class="ai-context-label">Active Question Context (${escapeHtml(q.type || "PYQ")}${q.year ? ` · ${escapeHtml(q.year)}` : ""})</div>
        <div>${q.question ? formatMarkdown(q.question) : escapeHtml(q.header || `Question ${refLabel} (${q.subtopic || q.chapter || ""})`)}</div>
      </div>
      <p class="muted-text">Ask for a step-by-step derivation, intuition, or why the other choices are wrong. Answers save automatically in this browser.</p>
    `);
    renderKaTeX(body);
    renderSavedAIHistory(body, ctxKey);

    if (input) {
      input.value = `Give a clear step-by-step derivation for Question ${refLabel} and highlight any common exam trap.`;
    }
    overlay.classList.add("active");
    overlay.setAttribute("aria-hidden", "false");
  }

  function openAITutorForChapter(subId, chapterTitle, chapterId) {
    modalState.activeQuestionContext = null;
    modalState.activeChapterContext = {
      subject_id: subId,
      chapter_id: chapterId || null,
      title: chapterTitle || ""
    };

    const overlay = document.getElementById("aiModalOverlay");
    const title = document.getElementById("aiModalTitle");
    const body = document.getElementById("aiModalBody");
    const input = document.getElementById("aiQueryInput");
    if (!overlay || !body) return;

    const ctxKey = getActiveAIContextKey();
    if (title) title.textContent = `Gemini AI Mentor — ${chapterTitle}`;
    body.innerHTML = sanitizeUntrustedHtml(`
      <div class="ai-context-box">
        <div class="ai-context-label">Active Chapter Context</div>
        <div><strong>${escapeHtml(chapterTitle)}</strong></div>
        <div class="muted-text">Subject: ${escapeHtml(String(subId || "").replace(/_/g, " "))}</div>
      </div>
      <p class="muted-text">Ask about key concepts, formula twists, or revision priorities strictly for this chapter. Answers save automatically in this browser.</p>
    `);
    renderSavedAIHistory(body, ctxKey);

    if (input) {
      input.value = `Summarize the must-know concepts and formulas for ${chapterTitle} with one worked example.`;
    }
    overlay.classList.add("active");
    overlay.setAttribute("aria-hidden", "false");
  }

  async function triggerAISearch() {
    const input = document.getElementById("aiQueryInput");
    const body = document.getElementById("aiModalBody");
    const sendBtn = document.getElementById("aiSendBtn");
    if (!input || !body || !input.value.trim()) return;

    const query = input.value.trim();
    const ctxKey = getActiveAIContextKey();
    const startedAt = Date.now();
    const loadingDiv = document.createElement("div");
    loadingDiv.className = "muted-text ai-loading";
    loadingDiv.textContent = "Retrieving local context and generating response...";
    body.appendChild(loadingDiv);
    body.scrollTop = body.scrollHeight;
    if (sendBtn) sendBtn.disabled = true;

    const timerId = window.setInterval(() => {
      const secs = Math.floor((Date.now() - startedAt) / 1000);
      loadingDiv.textContent = `Generating response... ${secs}s`;
    }, 1000);

    try {
      const data = await fetchJson(`${API_BASE}/api/ai/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          subject_id: modalState.activeChapterContext?.subject_id || modalState.getActiveSubject() || null,
          question_id: modalState.activeQuestionContext ? modalState.activeQuestionContext.id : null,
          chapter_id: modalState.activeChapterContext ? modalState.activeChapterContext.chapter_id : null,
          chapter_title: modalState.activeChapterContext ? modalState.activeChapterContext.title : null
        })
      });
      window.clearInterval(timerId);
      loadingDiv.remove();

      const savedAt = new Date().toISOString();
      appendSavedAIEntry(ctxKey, {
        query,
        answer: data.answer || "",
        source: data.source || "",
        usage: data.usage || null,
        retrieved_context: Array.isArray(data.retrieved_context) ? data.retrieved_context : [],
        saved_at: savedAt
      });

      const bar = body.querySelector("#aiHistoryBar");
      const count = getSavedAIEntries(ctxKey).length;
      if (bar) {
        bar.hidden = false;
        bar.innerHTML = `
          <span class="ai-history-label">${count} saved answer${count === 1 ? "" : "s"} (kept locally)</span>
          <button type="button" class="btn btn-outline btn-xs" id="aiClearHistoryBtn">Clear saved</button>
        `;
        const clearBtn = bar.querySelector("#aiClearHistoryBtn");
        if (clearBtn) {
          clearBtn.addEventListener("click", () => {
            clearSavedAIEntries(ctxKey);
            body.querySelectorAll(".ai-saved-turn").forEach((el) => el.remove());
            bar.hidden = true;
          });
        }
      }

      // Only append into DOM if user is still viewing the same question/chapter modal context
      if (getActiveAIContextKey() === ctxKey) {
        renderAIResponse(data, { query, savedAt, scroll: true });
      }
    } catch (err) {
      window.clearInterval(timerId);
      console.error("AI ask error:", err);
      loadingDiv.remove();
      const errDiv = document.createElement("div");
      errDiv.className = "ai-error-box";
      errDiv.textContent = "Error retrieving response from Gemini AI. Check server logs.";
      body.appendChild(errDiv);
    } finally {
      window.clearInterval(timerId);
      if (sendBtn) sendBtn.disabled = false;
    }
  }

  function renderAIResponse(data, opts = {}) {
    const body = document.getElementById("aiModalBody");
    if (!body) return;

    const sourcesHtml = (Array.isArray(data.retrieved_context) ? data.retrieved_context : [])
      .map((c) => `<span class="badge">${escapeHtml(c.title || "Source")} (${Math.round((Number(c.score) || 0) * 100)}%)</span>`)
      .join("");

    const usage = data.usage;
    const savedLabel = formatSavedTimestamp(opts.savedAt || data.saved_at);
    const usageText = usage
      ? `Source: ${data.source || "Gemini"} · Tokens: in=${usage.input_tokens ?? "?"}, out=${usage.output_tokens ?? "?"}, total=${usage.total_tokens ?? "?"}${savedLabel ? ` · Saved ${savedLabel}` : ""}`
      : `Source: ${data.source || "Offline RAG"}${savedLabel ? ` · Saved ${savedLabel}` : ""}`;

    const turn = document.createElement("div");
    turn.className = "ai-saved-turn";

    if (opts.query) {
      const qBubble = document.createElement("div");
      qBubble.className = "ai-query-bubble";
      qBubble.textContent = opts.query;
      turn.appendChild(qBubble);
    }

    const card = document.createElement("div");
    card.className = "ai-response-card";
    card.innerHTML = sanitizeUntrustedHtml(`
      ${sourcesHtml ? `<div class="ai-sources">${sourcesHtml}</div>` : ""}
      <div>${formatMarkdown(data.answer || "")}</div>
      <div class="ai-usage-line">${escapeHtml(usageText)}</div>
    `);
    turn.appendChild(card);

    body.appendChild(turn);
    if (opts.scroll !== false) body.scrollTop = body.scrollHeight;
    renderKaTeX(card);
  }

  function setupGlobalKeyHandlers() {
    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      const lightbox = document.getElementById("lightboxOverlay");
      if (lightbox && lightbox.classList.contains("active")) {
        closeLightbox();
        return;
      }
      const aiOverlay = document.getElementById("aiModalOverlay");
      if (aiOverlay && aiOverlay.classList.contains("active")) {
        closeModal(aiOverlay);
        return;
      }
      const evalOverlay = document.getElementById("evalModalOverlay");
      if (evalOverlay && evalOverlay.classList.contains("active")) {
        closeModal(evalOverlay);
        return;
      }
      const confirmOverlay = document.getElementById("mockSubmitOverlay");
      if (confirmOverlay && confirmOverlay.classList.contains("active")) {
        closeModal(confirmOverlay);
      }
    });
  }

  window.GATE = {
    API_BASE,
    PROGRESS_KEY,
    MOCKS_KEY,
    MOCK_ACTIVE_KEY,
    TIER_DEFS,
    TIER_BY_SUBJECT_ID,
    escapeHtml,
    sanitizeUntrustedHtml,
    isSafeAssetUrl,
    encodeSafeUrl,
    formatMarkdown,
    renderKaTeX,
    loadProgress,
    saveProgress,
    isAttemptStatus,
    summarizeEntries,
    summarizeQuestionSet,
    loadMockHistory,
    saveMockAttempt,
    loadActiveMockSession,
    saveActiveMockSession,
    loadNotesChecks,
    saveNotesChecks,
    getTierKey,
    getTierMeta,
    isHighYieldSubject,
    getSubjectSortRank,
    normalizeChoiceToken,
    parseChoiceSet,
    getSingleCorrectAnswer,
    evaluateNAT,
    formatNATExpected,
    formatCorrectAnswerLabel,
    getTypeBadgeClass,
    getDiffBadgeClass,
    formatSourceText,
    renderSolutionHtml,
    bindImageErrors,
    fetchJson,
    fetchSubjects,
    fetchFilters,
    fetchAllSubjectQuestions,
    fetchNotebook,
    fetchNotesIndex,
    fetchNotesModules,
    fetchNotesModule,
    fetchOriginalNotes,
    updateUrlParams,
    initSharedModals,
    openLightbox,
    closeLightbox,
    closeModal,
    showEvalModal,
    openAITutorForQuestion,
    openAITutorForChapter
  };
})();
