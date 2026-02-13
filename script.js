const historyEl = document.getElementById("history");
const displayEl = document.getElementById("display");
const keysEl = document.querySelector(".keys");

let current = "0";
let previous = "";
let operator = "";
let overwrite = false;

const formatResult = (value) => {
  if (!Number.isFinite(value)) {
    return "Error";
  }

  const rounded = Math.round((value + Number.EPSILON) * 1_000_000_000) / 1_000_000_000;
  return Number(rounded).toString();
};

const calculate = (a, b, op) => {
  const x = Number(a);
  const y = Number(b);

  switch (op) {
    case "+":
      return x + y;
    case "-":
      return x - y;
    case "*":
      return x * y;
    case "/":
      return y === 0 ? NaN : x / y;
    default:
      return y;
  }
};

const updateDisplay = () => {
  displayEl.textContent = current;
  historyEl.textContent = previous && operator ? `${previous} ${operator}` : "";
};

const inputDigit = (digit) => {
  if (overwrite) {
    current = digit;
    overwrite = false;
    return;
  }

  current = current === "0" ? digit : current + digit;
};

const inputDecimal = () => {
  if (overwrite) {
    current = "0.";
    overwrite = false;
    return;
  }

  if (!current.includes(".")) {
    current += ".";
  }
};

const clearAll = () => {
  current = "0";
  previous = "";
  operator = "";
  overwrite = false;
};

const chooseOperator = (nextOperator) => {
  if (operator && !overwrite) {
    const result = calculate(previous, current, operator);
    current = formatResult(result);
  }

  previous = current;
  operator = nextOperator;
  overwrite = true;
};

const runEquals = () => {
  if (!operator || !previous) {
    return;
  }

  const result = calculate(previous, current, operator);
  current = formatResult(result);
  previous = "";
  operator = "";
  overwrite = true;
};

const applyPercent = () => {
  current = formatResult(Number(current) / 100);
};

const backspace = () => {
  if (overwrite) {
    return;
  }

  current = current.length > 1 ? current.slice(0, -1) : "0";
};

keysEl.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) {
    return;
  }

  const { action, value } = button.dataset;

  if (action === "digit") {
    inputDigit(value);
  }

  if (action === "decimal") {
    inputDecimal();
  }

  if (action === "clear") {
    clearAll();
  }

  if (action === "delete") {
    backspace();
  }

  if (action === "percent") {
    applyPercent();
  }

  if (action === "operator") {
    chooseOperator(value);
  }

  if (action === "equals") {
    runEquals();
  }

  updateDisplay();
});

window.addEventListener("keydown", (event) => {
  if (/^[0-9]$/.test(event.key)) {
    inputDigit(event.key);
  }

  if (event.key === ".") {
    inputDecimal();
  }

  if (["+", "-", "*", "/"].includes(event.key)) {
    chooseOperator(event.key);
  }

  if (event.key === "%") {
    applyPercent();
  }

  if (event.key === "Enter" || event.key === "=") {
    runEquals();
  }

  if (event.key === "Backspace") {
    backspace();
  }

  if (event.key.toLowerCase() === "c" || event.key === "Escape") {
    clearAll();
  }

  updateDisplay();
});

updateDisplay();
