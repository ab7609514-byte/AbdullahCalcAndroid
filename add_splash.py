from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8")

if 'id="splash-screen"' in html:
    print("Splash screen already exists!")
    raise SystemExit

css = """
#splash-screen {
  position:fixed;
  inset:0;
  z-index:9999;
  display:flex;
  flex-direction:column;
  justify-content:center;
  align-items:center;
  background:radial-gradient(circle,#164e63,#080d18 75%);
  color:white;
  text-align:center;
  transition:opacity .7s ease;
}
#splash-screen h1 {
  color:#67e8f9;
  font-size:32px;
  letter-spacing:2px;
}
#splash-screen p {color:#cbd5e1;}
#splash-screen button {
  margin-top:25px;
  padding:14px 30px;
  background:#0891b2;
  border:0;
  border-radius:14px;
  color:white;
}
.splash-hidden {
  opacity:0;
  pointer-events:none;
}
"""

markup = """
<div id="splash-screen">
  <div style="font-size:65px">🧮</div>
  <h1>ABDULLAH CALC</h1>
  <p>PROFESSIONAL EDITION</p>
  <p>Welcome Abdullah</p>
  <button onclick="closeSplash()">START CALCULATOR</button>
</div>
"""

script = """
<script>
function closeSplash() {
  const splash = document.getElementById("splash-screen");
  splash.classList.add("splash-hidden");
  setTimeout(() => splash.remove(), 750);
}
</script>
"""

if "</style>" not in html or "<body" not in html or "</body>" not in html:
    print("Required HTML sections not found. No changes made.")
    raise SystemExit(1)

pos = html.rfind("</style>")
html = html[:pos] + css + "\\n" + html[pos:]

pos = html.find(">", html.find("<body")) + 1
html = html[:pos] + "\\n" + markup + html[pos:]

pos = html.rfind("</body>")
html = html[:pos] + script + "\\n" + html[pos:]

p.write_text(html, encoding="utf-8")
print("Splash screen added successfully!")
