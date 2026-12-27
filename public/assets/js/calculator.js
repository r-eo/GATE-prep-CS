/**
 * calculator.js
 * Official GATE TCS iON Scientific Calculator Emulation
 * Supports standard trigonometric, logarithmic, power, factorial, memory,
 * degree/radian toggles, and draggable modal positioning.
 */

(function() {
  let memory = 0;
  let isRadian = true;
  let currentExpr = "";
  let resultValue = "0";

  function initCalculator() {
    // Inject calculator floating button & modal into DOM if not present
    if (document.getElementById("gateCalcContainer")) return;

    const calcHTML = `
      <!-- Floating Trigger Button -->
      <button id="gateCalcTriggerBtn" class="gate-calc-floating-btn" title="Open Official GATE TCS iON Scientific Calculator">
        <span class="calc-icon" aria-hidden="true">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="11" x2="8.01" y2="11"/><line x1="12" y1="11" x2="12.01" y2="11"/><line x1="16" y1="11" x2="16.01" y2="11"/><line x1="8" y1="15" x2="8.01" y2="15"/><line x1="12" y1="15" x2="12.01" y2="15"/><line x1="16" y1="15" x2="16.01" y2="19"/><line x1="8" y1="19" x2="8.01" y2="19"/><line x1="12" y1="19" x2="12.01" y2="19"/></svg>
        </span>
        <span class="calc-label">GATE Calculator</span>
      </button>

      <!-- Draggable Calculator Window -->
      <div id="gateCalcContainer" class="gate-calc-window" style="display: none;">
        <div id="gateCalcHeader" class="gate-calc-header">
          <div class="calc-title">
            <span class="calc-badge">TCS iON</span>
            <span>Virtual Scientific Calculator</span>
          </div>
          <div class="calc-controls">
            <button id="gateCalcMinBtn" class="calc-ctrl-btn" title="Minimize">_</button>
            <button id="gateCalcCloseBtn" class="calc-ctrl-btn" title="Close">✕</button>
          </div>
        </div>

        <div class="gate-calc-body">
          <!-- Display Screen -->
          <div class="gate-calc-screen">
            <div id="calcHistory" class="calc-history"></div>
            <div id="calcDisplay" class="calc-main-display">0</div>
          </div>

          <!-- Mode / Memory Status Bar -->
          <div class="calc-status-bar">
            <div class="angle-mode-toggle">
              <label><input type="radio" name="angleMode" value="deg" id="calcModeDeg"> Deg</label>
              <label><input type="radio" name="angleMode" value="rad" id="calcModeRad" checked> Rad</label>
            </div>
            <div class="memory-indicators">
              <span id="calcMemIndicator" class="mem-tag" style="display: none;">M</span>
            </div>
          </div>

          <!-- Keypad Grid -->
          <div class="calc-keypad-grid">
            <!-- Row 1: Memory & Clear -->
            <button class="calc-btn btn-func" data-action="mc">MC</button>
            <button class="calc-btn btn-func" data-action="mr">MR</button>
            <button class="calc-btn btn-func" data-action="ms">MS</button>
            <button class="calc-btn btn-func" data-action="mplus">M+</button>
            <button class="calc-btn btn-func" data-action="mminus">M-</button>
            <button class="calc-btn btn-danger" data-action="clear">C</button>
            <button class="calc-btn btn-warning" data-action="backspace">⌫</button>

            <!-- Row 2: Trig & Powers -->
            <button class="calc-btn btn-func" data-action="sin">sin</button>
            <button class="calc-btn btn-func" data-action="cos">cos</button>
            <button class="calc-btn btn-func" data-action="tan">tan</button>
            <button class="calc-btn btn-func" data-action="pow" data-val="^">xʸ</button>
            <button class="calc-btn btn-func" data-action="sqr">x²</button>
            <button class="calc-btn btn-func" data-action="sqrt">√x</button>
            <button class="calc-btn btn-op" data-action="op" data-val="/">÷</button>

            <!-- Row 3: Inverse Trig & Logs -->
            <button class="calc-btn btn-func" data-action="asin">sin⁻¹</button>
            <button class="calc-btn btn-func" data-action="acos">cos⁻¹</button>
            <button class="calc-btn btn-func" data-action="atan">tan⁻¹</button>
            <button class="calc-btn btn-func" data-action="ln">ln</button>
            <button class="calc-btn btn-func" data-action="log">log₁₀</button>
            <button class="calc-btn btn-func" data-action="log2">log₂</button>
            <button class="calc-btn btn-op" data-action="op" data-val="*">×</button>

            <!-- Row 4: Constants & Digits 7 8 9 -->
            <button class="calc-btn btn-func" data-action="pi">π</button>
            <button class="calc-btn btn-func" data-action="e">e</button>
            <button class="calc-btn btn-func" data-action="fact">n!</button>
            <button class="calc-btn btn-num" data-action="num" data-val="7">7</button>
            <button class="calc-btn btn-num" data-action="num" data-val="8">8</button>
            <button class="calc-btn btn-num" data-action="num" data-val="9">9</button>
            <button class="calc-btn btn-op" data-action="op" data-val="-">−</button>

            <!-- Row 5: Parens & Digits 4 5 6 -->
            <button class="calc-btn btn-func" data-action="lparen">(</button>
            <button class="calc-btn btn-func" data-action="rparen">)</button>
            <button class="calc-btn btn-func" data-action="inv">1/x</button>
            <button class="calc-btn btn-num" data-action="num" data-val="4">4</button>
            <button class="calc-btn btn-num" data-action="num" data-val="5">5</button>
            <button class="calc-btn btn-num" data-action="num" data-val="6">6</button>
            <button class="calc-btn btn-op" data-action="op" data-val="+">+</button>

            <!-- Row 6: Mod, Exp, Digits 1 2 3 -->
            <button class="calc-btn btn-func" data-action="mod">%</button>
            <button class="calc-btn btn-func" data-action="exp">exp</button>
            <button class="calc-btn btn-func" data-action="abs">|x|</button>
            <button class="calc-btn btn-num" data-action="num" data-val="1">1</button>
            <button class="calc-btn btn-num" data-action="num" data-val="2">2</button>
            <button class="calc-btn btn-num" data-action="num" data-val="3">3</button>
            <button class="calc-btn btn-equals" data-action="equals" rowspan="2">=</button>

            <!-- Row 7: 0, Decimal, Sign -->
            <button class="calc-btn btn-num" data-action="num" data-val="0" style="grid-column: span 2;">0</button>
            <button class="calc-btn btn-num" data-action="dot">.</button>
            <button class="calc-btn btn-func" data-action="sign">±</button>
            <button class="calc-btn btn-func" data-action="pow10">10ˣ</button>
            <button class="calc-btn btn-func" data-action="cbrt">∛x</button>
          </div>
        </div>
      </div>
    `;

    const div = document.createElement("div");
    div.innerHTML = calcHTML;
    document.body.appendChild(div);

    attachCalculatorListeners();
    makeDraggable(document.getElementById("gateCalcContainer"), document.getElementById("gateCalcHeader"));
  }

  function factorial(n) {
    if (n < 0) return NaN;
    if (n === 0 || n === 1) return 1;
    let res = 1;
    for (let i = 2; i <= Math.min(n, 170); i++) res *= i;
    return res;
  }

  function updateDisplay() {
    const disp = document.getElementById("calcDisplay");
    const hist = document.getElementById("calcHistory");
    if (disp) disp.innerText = currentExpr || resultValue;
    if (hist) hist.innerText = currentExpr && resultValue !== "0" ? `Ans = ${resultValue}` : "";
  }

  // Safe recursive-descent arithmetic parser (replaces dynamic new Function/eval)
  function safeEvalArithmetic(expr) {
    const tokens = [];
    let i = 0;
    while (i < expr.length) {
      const ch = expr[i];
      if (/\s/.test(ch)) {
        i++;
      } else if (/[0-9.]/.test(ch)) {
        let numStr = "";
        let dots = 0;
        while (i < expr.length && /[0-9.]/.test(expr[i])) {
          if (expr[i] === ".") dots++;
          if (dots > 1) throw new Error("Invalid number");
          numStr += expr[i++];
        }
        tokens.push({ type: "num", value: parseFloat(numStr) });
      } else if ("+-*/%^()".includes(ch)) {
        tokens.push({ type: "op", value: ch });
        i++;
      } else {
        throw new Error(`Unsupported character: ${ch}`);
      }
    }

    let pos = 0;
    const peek = () => tokens[pos];
    const consume = () => tokens[pos++];

    function parseExpr() {
      let left = parseTerm();
      while (peek() && peek().type === "op" && (peek().value === "+" || peek().value === "-")) {
        const op = consume().value;
        const right = parseTerm();
        left = op === "+" ? left + right : left - right;
      }
      return left;
    }

    function parseTerm() {
      let left = parsePower();
      while (peek() && peek().type === "op" && (peek().value === "*" || peek().value === "/" || peek().value === "%")) {
        const op = consume().value;
        const right = parsePower();
        if (op === "*") left *= right;
        else if (op === "/") left /= right;
        else left %= right;
      }
      return left;
    }

    function parsePower() {
      let base = parseUnary();
      if (peek() && peek().type === "op" && peek().value === "^") {
        consume();
        const exp = parsePower(); // right-associative
        base = Math.pow(base, exp);
      }
      return base;
    }

    function parseUnary() {
      if (peek() && peek().type === "op" && (peek().value === "+" || peek().value === "-")) {
        const op = consume().value;
        const val = parseUnary();
        return op === "-" ? -val : val;
      }
      return parsePrimary();
    }

    function parsePrimary() {
      const tok = peek();
      if (!tok) throw new Error("Unexpected end of expression");
      if (tok.type === "num") {
        consume();
        return tok.value;
      }
      if (tok.type === "op" && tok.value === "(") {
        consume();
        const val = parseExpr();
        if (!peek() || peek().value !== ")") throw new Error("Missing closing parenthesis");
        consume();
        return val;
      }
      throw new Error("Unexpected token");
    }

    const result = parseExpr();
    if (pos !== tokens.length) throw new Error("Trailing tokens");
    return result;
  }

  function evaluateExpression() {
    if (!currentExpr) return;
    try {
      let res = safeEvalArithmetic(currentExpr);
      if (typeof res === "number") {
        if (!Number.isFinite(res)) res = "Overflow / Error";
        else res = parseFloat(res.toPrecision(10)).toString();
      }
      resultValue = res.toString();
      currentExpr = resultValue;
      updateDisplay();
    } catch (e) {
      resultValue = "Error";
      updateDisplay();
    }
  }

  function attachCalculatorListeners() {
    const triggerBtn = document.getElementById("gateCalcTriggerBtn");
    const calcWindow = document.getElementById("gateCalcContainer");
    const closeBtn = document.getElementById("gateCalcCloseBtn");
    const minBtn = document.getElementById("gateCalcMinBtn");

    triggerBtn.addEventListener("click", () => {
      calcWindow.style.display = calcWindow.style.display === "none" ? "block" : "none";
    });

    closeBtn.addEventListener("click", () => {
      calcWindow.style.display = "none";
    });

    minBtn.addEventListener("click", () => {
      calcWindow.style.display = "none";
    });

    // Angle mode
    document.getElementById("calcModeRad").addEventListener("change", () => { isRadian = true; });
    document.getElementById("calcModeDeg").addEventListener("change", () => { isRadian = false; });

    // Keypad clicks
    document.querySelectorAll(".calc-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const action = btn.getAttribute("data-action");
        const val = btn.getAttribute("data-val");

        switch (action) {
          case "num":
          case "op":
            currentExpr += val;
            break;
          case "dot":
            currentExpr += ".";
            break;
          case "lparen":
            currentExpr += "(";
            break;
          case "rparen":
            currentExpr += ")";
            break;
          case "clear":
            currentExpr = "";
            resultValue = "0";
            break;
          case "backspace":
            currentExpr = currentExpr.slice(0, -1);
            break;
          case "equals":
            evaluateExpression();
            break;
          case "pi":
            currentExpr += Math.PI.toFixed(8);
            break;
          case "e":
            currentExpr += Math.E.toFixed(8);
            break;
          case "sin": {
            const v = parseFloat(currentExpr || resultValue);
            const rad = isRadian ? v : (v * Math.PI) / 180;
            currentExpr = Math.sin(rad).toPrecision(8).toString();
            break;
          }
          case "cos": {
            const v = parseFloat(currentExpr || resultValue);
            const rad = isRadian ? v : (v * Math.PI) / 180;
            currentExpr = Math.cos(rad).toPrecision(8).toString();
            break;
          }
          case "tan": {
            const v = parseFloat(currentExpr || resultValue);
            const rad = isRadian ? v : (v * Math.PI) / 180;
            currentExpr = Math.tan(rad).toPrecision(8).toString();
            break;
          }
          case "asin": {
            const v = parseFloat(currentExpr || resultValue);
            let rad = Math.asin(v);
            currentExpr = (isRadian ? rad : (rad * 180) / Math.PI).toPrecision(8).toString();
            break;
          }
          case "acos": {
            const v = parseFloat(currentExpr || resultValue);
            let rad = Math.acos(v);
            currentExpr = (isRadian ? rad : (rad * 180) / Math.PI).toPrecision(8).toString();
            break;
          }
          case "atan": {
            const v = parseFloat(currentExpr || resultValue);
            let rad = Math.atan(v);
            currentExpr = (isRadian ? rad : (rad * 180) / Math.PI).toPrecision(8).toString();
            break;
          }
          case "ln": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.log(v).toPrecision(8).toString();
            break;
          }
          case "log": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.log10(v).toPrecision(8).toString();
            break;
          }
          case "log2": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.log2(v).toPrecision(8).toString();
            break;
          }
          case "sqr": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = (v * v).toString();
            break;
          }
          case "sqrt": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.sqrt(v).toPrecision(8).toString();
            break;
          }
          case "cbrt": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.cbrt(v).toPrecision(8).toString();
            break;
          }
          case "inv": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = (1 / v).toPrecision(8).toString();
            break;
          }
          case "abs": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.abs(v).toString();
            break;
          }
          case "sign": {
            if (currentExpr.startsWith("-")) currentExpr = currentExpr.substring(1);
            else currentExpr = "-" + currentExpr;
            break;
          }
          case "fact": {
            const v = parseInt(currentExpr || resultValue);
            currentExpr = factorial(v).toString();
            break;
          }
          case "pow10": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.pow(10, v).toString();
            break;
          }
          case "exp": {
            const v = parseFloat(currentExpr || resultValue);
            currentExpr = Math.exp(v).toPrecision(8).toString();
            break;
          }
          case "mod":
            currentExpr += "%";
            break;
          case "mc":
            memory = 0;
            document.getElementById("calcMemIndicator").style.display = "none";
            break;
          case "mr":
            currentExpr += memory.toString();
            break;
          case "ms":
            memory = parseFloat(currentExpr || resultValue) || 0;
            document.getElementById("calcMemIndicator").style.display = "inline-block";
            break;
          case "mplus":
            memory += parseFloat(currentExpr || resultValue) || 0;
            document.getElementById("calcMemIndicator").style.display = "inline-block";
            break;
          case "mminus":
            memory -= parseFloat(currentExpr || resultValue) || 0;
            document.getElementById("calcMemIndicator").style.display = "inline-block";
            break;
        }
        updateDisplay();
      });
    });
  }

  function makeDraggable(el, handle) {
    let pos1 = 0, pos2 = 0, pos3 = 0, pos4 = 0;
    handle.onmousedown = dragMouseDown;

    function dragMouseDown(e) {
      e = e || window.event;
      e.preventDefault();
      pos3 = e.clientX;
      pos4 = e.clientY;
      document.onmouseup = closeDragElement;
      document.onmousemove = elementDrag;
    }

    function elementDrag(e) {
      e = e || window.event;
      e.preventDefault();
      pos1 = pos3 - e.clientX;
      pos2 = pos4 - e.clientY;
      pos3 = e.clientX;
      pos4 = e.clientY;
      el.style.top = (el.offsetTop - pos2) + "px";
      el.style.left = (el.offsetLeft - pos1) + "px";
      el.style.bottom = "auto";
      el.style.right = "auto";
    }

    function closeDragElement() {
      document.onmouseup = null;
      document.onmousemove = null;
    }
  }

  // Initialize upon DOM readiness
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initCalculator);
  } else {
    initCalculator();
  }
})();
