from pathlib import Path

p = Path("index.html")
s = p.read_text()

if 'id="memory-panel"' in s:
    print("الميزات موجودة مسبقاً، ما تم تغيير الملف.")
    raise SystemExit

panel = r'''
<div id="memory-panel" class="advanced-panel">
  <h3>🧠 ذاكرة الحاسبة</h3>
  <div class="advanced-buttons">
    <button onclick="memoryAdd()">M+</button>
    <button onclick="memorySubtract()">M−</button>
    <button onclick="memoryRecall()">MR</button>
    <button onclick="memoryClear()">MC</button>
  </div>
  <p id="memory-status">الذاكرة: 0</p>
</div>

<div id="converter-panel" class="advanced-panel">
  <h3>🔄 محوّل الوحدات</h3>
  <select id="unit-type" onchange="updateUnitOptions()">
    <option value="length">الطول</option>
    <option value="weight">الوزن</option>
    <option value="temperature">الحرارة</option>
  </select>
  <input id="unit-value" type="number" placeholder="أدخل القيمة">
  <select id="unit-from"></select>
  <select id="unit-to"></select>
  <button onclick="convertUnits()">تحويل</button>
  <p id="unit-result">النتيجة تظهر هنا</p>
</div>
'''

style = r'''
<style>
.advanced-panel {
  margin: 14px 0;
  padding: 14px;
  background: #0b1728;
  border: 1px solid #263b55;
  border-radius: 14px;
}
.advanced-panel h3 {
  color: #67e8f9;
  margin: 4px 0 12px;
}
.advanced-buttons {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 7px;
}
.advanced-panel select,
.advanced-panel input {
  width: 100%;
  padding: 12px;
  margin: 5px 0;
  border: 0;
  border-radius: 9px;
  background: #26364d;
  color: white;
  font-size: 16px;
}
.advanced-panel p {
  color: #a5f3fc;
  overflow-wrap: anywhere;
}
</style>
'''

# Insert panels after the main keypad
marker = '  <div class="scientific" id="scientific-panel">'
if marker not in s:
    raise SystemExit("ما لكيت لوحة الآلة العلمية. لم يتم تعديل الملف.")

s = s.replace(marker, panel + "\n" + marker, 1)

# Add CSS before the closing head tag
if "</head>" not in s:
    raise SystemExit("ما لكيت نهاية head.")
s = s.replace("</head>", style + "\n</head>", 1)

# Add persistent last-result saving
if 'let lastResult = "0";' not in s:
    raise SystemExit("ما لكيت متغير lastResult.")

s = s.replace(
    'let lastResult = "0";',
    'let lastResult = localStorage.getItem("calcLastResult") || "0";',
    1
)

# Save every new calculation result
s = s.replace(
    'lastResult = formatted;',
    'lastResult = formatted;\n    localStorage.setItem("calcLastResult", formatted);'
)

# Append advanced functionality before the first closing script tag
marker = "</script>"
js = r'''
// Persistent calculator memory
let calcMemory = Number(localStorage.getItem("calcMemory") || 0);

function currentNumber() {
  const n = Number(expression || result.textContent || 0);
  if (!Number.isFinite(n)) throw Error("قيمة غير صالحة");
  return n;
}
function updateMemoryStatus() {
  document.getElementById("memory-status").textContent =
    "الذاكرة: " + calcMemory;
}
function memoryAdd() {
  calcMemory += currentNumber();
  localStorage.setItem("calcMemory", calcMemory);
  updateMemoryStatus();
}
function memorySubtract() {
  calcMemory -= currentNumber();
  localStorage.setItem("calcMemory", calcMemory);
  updateMemoryStatus();
}
function memoryRecall() {
  expression = String(calcMemory);
  update();
}
function memoryClear() {
  calcMemory = 0;
  localStorage.setItem("calcMemory", "0");
  updateMemoryStatus();
}

// Unit converter
const unitSets = {
  length: {
    "متر": 1, "كيلومتر": 1000, "سنتيمتر": 0.01,
    "مليمتر": 0.001, "ميل": 1609.344, "قدم": 0.3048
  },
  weight: {
    "كيلوغرام": 1, "غرام": 0.001, "مليغرام": 0.000001,
    "طن": 1000, "رطل": 0.45359237
  },
  temperature: {
    "مئوية": "c", "فهرنهايت": "f", "كلفن": "k"
  }
};

function updateUnitOptions() {
  const type = document.getElementById("unit-type").value;
  const names = Object.keys(unitSets[type]);
  for (const id of ["unit-from", "unit-to"]) {
    const select = document.getElementById(id);
    select.innerHTML = "";
    names.forEach(name => {
      const option = document.createElement("option");
      option.value = name;
      option.textContent = name;
      select.appendChild(option);
    });
  }
  if (names.length > 1) {
    document.getElementById("unit-to").selectedIndex = 1;
  }
  document.getElementById("unit-result").textContent =
    "أدخل القيمة واضغط تحويل";
}

function convertUnits() {
  const type = document.getElementById("unit-type").value;
  const value = Number(document.getElementById("unit-value").value);
  const from = document.getElementById("unit-from").value;
  const to = document.getElementById("unit-to").value;
  const output = document.getElementById("unit-result");

  if (!Number.isFinite(value) ||
      document.getElementById("unit-value").value.trim() === "") {
    output.textContent = "أدخل قيمة صحيحة";
    return;
  }

  let answer;
  if (type === "temperature") {
    let c;
    if (from === "مئوية") c = value;
    else if (from === "فهرنهايت") c = (value - 32) * 5 / 9;
    else c = value - 273.15;

    if (to === "مئوية") answer = c;
    else if (to === "فهرنهايت") answer = c * 9 / 5 + 32;
    else answer = c + 273.15;
  } else {
    answer = value * unitSets[type][from] / unitSets[type][to];
  }

  if (!Number.isFinite(answer)) {
    output.textContent = "تعذر التحويل";
    return;
  }

  answer = Number(answer.toPrecision(12));
  output.textContent = value + " " + from + " = " + answer + " " + to;
}

updateMemoryStatus();
updateUnitOptions();
'''

s = s.replace(marker, js + "\n" + marker, 1)

p.write_text(s)
print("تمت إضافة الذاكرة ومحوّل الوحدات وحفظ آخر نتيجة.")
