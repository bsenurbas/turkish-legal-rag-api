// Arayüz: soruyu /ask adresine gönderir, cevabı ve dayandığı maddeyi yan yana gösterir.
const $ = (id) => document.getElementById(id);

// Kanunun bölümleri: [ad, bölümün son maddesi]
const CHAPTERS = [
  ["Genel", 7], ["İş sözleşmesi", 31], ["Ücret ve izin", 62], ["Çalışma süreleri", 76],
  ["Denetim", 97], ["Cezalar", 108], ["Son hükümler", Infinity], ["Kıdem tazminatı"],
];

let articles = new Map();
let marked = []; // fihristte sarı görünen maddeler
let answered = null; // son cevap; başka maddeye bakınca geri dönebilmek için

// Metin her zaman textContent ile yazılır: modelden gelen yazı sayfada kod olarak çalışamaz
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

const articleName = (id) => (/^\d/.test(id) ? id : id[0].toLocaleUpperCase("tr") + id.slice(1));

function chapterOf(id) {
  if (id.startsWith("1475/")) return CHAPTERS.length - 1; // eski kanundan kalan tek madde
  const number = /^\d/.test(id) ? parseInt(id, 10) : Infinity; // ek ve geçici maddeler sonda
  return CHAPTERS.findIndex(([, last]) => number <= last);
}

function drawChapters() {
  $("chapters").replaceChildren(...CHAPTERS.map(([name], n) => {
    const button = el("button", "", name);
    button.type = "button";
    button.style.setProperty("--n", n);
    button.onclick = () => openChapter(n);
    return button;
  }));
}

// Bazı maddelerin kanunda başlığı yok, onlara başlığı biz verdik (data/basliklar.json)
const titleOf = (a) => a.title || a.our_title;

function titleButton(a) {
  const button = el("button", marked.includes(a.article) ? "on" : "");
  button.type = "button";
  button.append(el("b", "", articleName(a.article)), el("span", "", titleOf(a)));
  button.onclick = () => $("ask").disabled || showArticle(a.article);
  return button;
}

// Bütün bölümlerin listesi baştan üst üste çizilir, yalnızca açık olan görünür.
// Böylece alan hep en uzun bölüm kadar yer kaplar ve bölüm değişince sayfa zıplamaz.
function drawTitles() {
  $("titles").replaceChildren(...CHAPTERS.map((_, n) => {
    const panel = el("div", "panel");
    panel.append(...[...articles.values()].filter((a) => chapterOf(a.article) === n).map(titleButton));
    return panel;
  }));
}

function openChapter(chapter) {
  [...$("chapters").children].forEach((button, n) => {
    button.classList.toggle("open", n === chapter);
    button.setAttribute("aria-expanded", n === chapter);
    if (n === chapter) $("chapters").scrollLeft = button.offsetLeft - 20; // telefonda bölümler yana kayar
  });
  [...$("titles").children].forEach((panel, n) => panel.classList.toggle("open", n === chapter));
}

// Kaynak maddeleri fihristte sarıya boyar ve ilkinin bölümünü açar
function mark(ids) {
  marked = ids;
  drawTitles();
  openChapter(ids.length ? chapterOf(ids[0]) : [...$("chapters").children].findIndex((b) => b.classList.contains("open")));
}

// Maddede, cevapla art arda en az üç kelimesi aynı olan yerleri bulur: [başlangıç, bitiş]
function sharedParts(text, answer) {
  // Kanun "onbeş", "yedibuçuk" yazıyor, model "on beş", "yedi buçuk": sayılar iki kelime sayılır
  const number = /(?<![\p{L}])(on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|\p{L}{2,5}(?=buçuk))(?=(bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|buçuk)(?!\p{L}))|[\p{L}\p{N}]+/giu;
  const words = (s) => [...s.matchAll(number)];
  const plain = (m) => m[0].toLocaleLowerCase("tr");
  const own = words(text);
  const known = new Set();
  const reply = words(answer).map(plain);
  for (let i = 0; i + 2 < reply.length; i++) known.add(reply.slice(i, i + 3).join(" "));
  const parts = [];
  for (let i = 0; i + 2 < own.length; i++) {
    if (!known.has(own.slice(i, i + 3).map(plain).join(" "))) continue;
    const start = own[i].index;
    const end = own[i + 2].index + own[i + 2][0].length;
    const last = parts.at(-1);
    if (last && start <= last[1]) last[1] = end;
    else parts.push([start, end]);
  }
  return parts;
}

function drawSheet(source, answer = "") {
  const sheet = el("article", "sheet");
  const heading = el("h2");
  heading.append(el("b", "", articleName(source.article)), el("span", "", titleOf(articles.get(source.article))));
  const body = el("div", "text");
  body.tabIndex = 0;
  const parts = sharedParts(source.text, answer);
  // a), b), I- gibi bentler okunabilsin diye yeni satırdan başlar
  const cuts = [0, ...[...source.text.matchAll(/(?<=\s)(?:[a-zçğıöşü]\)|[IVX]+\s?-|\d\.(?=\s[(A-ZÇĞİÖŞÜ]))\s/g)].map((m) => m.index), source.text.length];
  for (let i = 0; i + 1 < cuts.length; i++) {
    const [from, to] = [cuts[i], cuts[i + 1]];
    const line = el("p", i ? "item" : "");
    let at = from;
    for (const [start, end] of parts) {
      if (end <= from || start >= to) continue;
      const [s, e] = [Math.max(start, from), Math.min(end, to)];
      line.append(source.text.slice(at, s), el("mark", "", source.text.slice(s, e)));
      at = e;
    }
    line.append(source.text.slice(at, to));
    if (line.textContent.trim()) body.append(line);
  }
  sheet.append(heading);
  if (!source.title) sheet.append(el("p", "ours", "Bu maddenin kanunda başlığı yok, başlığı biz ekledik."));
  sheet.append(body);
  return sheet;
}

function show(replyParts, sheets, ids) {
  document.body.classList.remove("fresh");
  $("desk").hidden = false;
  $("reply").hidden = !replyParts.length;
  $("reply").replaceChildren(...replyParts);
  $("sheets").hidden = !sheets.length;
  $("sheets").replaceChildren(...sheets);
  for (const sheet of sheets) {
    const [text, mark] = [sheet.querySelector(".text"), sheet.querySelector("mark")];
    if (mark) text.scrollTop = mark.getBoundingClientRect().top - text.getBoundingClientRect().top - 60;
  }
  mark(ids);
}

function showAnswer() {
  const { question, reply } = answered;
  const parts = [el("p", "asked", question), el("p", "answer", reply.short_answer || reply.answer)];
  if (reply.found) {
    parts.push(el("p", "detail", reply.answer));
    parts.push(el("p", "check", "Maddede sarıyla işaretli yerler, cevapta da geçen sözler. Sayıları ve şartları maddeden kontrol et."));
    parts.push(el("p", "", reply.disclaimer));
  } else {
    parts.push(el("p", "", "Sorun iş hayatıyla ilgiliyse başka kelimelerle sormayı dene ya da aşağıdaki fihristten maddeleri kendin oku."));
  }
  show(parts, reply.sources.map((s) => drawSheet(s, `${reply.short_answer} ${reply.answer}`)), reply.sources.map((s) => s.article));
}

async function showArticle(id) {
  const parts = [];
  if (answered) {
    const back = el("button", "back", "Cevaba dön");
    back.type = "button";
    back.onclick = showAnswer;
    parts.push(el("p", "asked", answered.question), back);
  }
  const near = el("div", "near");
  parts.push(near);
  show(parts, [drawSheet(articles.get(id))], [id]);
  $("desk").scrollIntoView({ block: "start" });
  try {
    const response = await fetch(`/articles/${encodeURIComponent(id)}/similar`);
    if (!response.ok) return;
    const ids = await response.json();
    near.append(el("h2", "", "Yakın maddeler"), ...ids.map((n) => titleButton(articles.get(n))));
  } catch {
    // Liste gelmezse madde yine okunur
  }
}

function showProblem(question, message) {
  answered = null;
  const again = el("button", "back", "Yeniden dene");
  again.type = "button";
  again.onclick = () => send(question);
  show([el("p", "asked", question), el("p", "answer", message), again], [], []);
}

let slowTimer; // cevap gecikirse kullanıcı sayfanın takıldığını sanmasın

function setBusy(busy) {
  clearTimeout(slowTimer);
  $("status").textContent = "";
  if (busy) {
    slowTimer = setTimeout(() => {
      $("status").textContent = "Normalden uzun sürüyor, dil modeli yoğun olabilir. Bekliyoruz.";
    }, 6000);
  }
  document.body.classList.toggle("busy", busy);
  $("ask").disabled = busy;
  $("ask").textContent = busy ? "Aranıyor" : "Sor";
  for (const b of $("examples").querySelectorAll("button")) b.disabled = busy;
}

const post = (path, question) =>
  fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question }) });

// Benzer bir sorunun cevabı hazırsa önce onu önerir. Benzer soruların cevabı ters olabileceği için kararı kullanıcı verir.
async function ask(question) {
  setBusy(true);
  let similar = [];
  try {
    const response = await post("/suggest", question);
    if (response.ok) similar = await response.json();
  } catch {
    // Öneri gelmezse soru normal yoldan sorulur
  }
  setBusy(false);
  if (similar.length) showSuggestions(question, similar);
  else await send(question);
}

function showSuggestions(question, similar) {
  answered = null;
  const choice = (text, className, onclick) => {
    const button = el("button", className, text);
    button.type = "button";
    button.onclick = onclick;
    return button;
  };
  const choices = el("div", "choices");
  choices.append(...similar.map((text) => choice(text, "similar", () => {
    $("question").value = text;
    fitQuestion();
    send(text);
  })));
  choices.append(choice("Hayır, kendi sorumu sor", "back", () => send(question)));
  show([
    el("p", "asked", question),
    el("p", "answer", "Şunu mu demek istedin?"),
    el("p", "", "Cevabı hazır, hemen görebilirsin. Küçük bir fark cevabı değiştirebilir, sorunla aynı olduğundan emin ol."),
    choices,
  ], [], []);
  $("reply").focus({ preventScroll: true });
}

async function send(question) {
  setBusy(true);
  try {
    const response = await post("/ask", question);
    const reply = await response.json();
    if (response.ok) {
      answered = { question, reply };
      showAnswer();
    } else {
      showProblem(question, response.status === 422 ? "Soru 3 ile 500 karakter arasında olmalı." : reply.detail);
    }
  } catch {
    showProblem(question, "Sunucuya ulaşılamadı. Servisin çalıştığını kontrol edip yeniden sor.");
  }
  setBusy(false);
  $("reply").focus({ preventScroll: true });
  if ($("reply").getBoundingClientRect().top > innerHeight * 0.6) $("desk").scrollIntoView({ block: "start" });
}

function fitQuestion() {
  const box = $("question");
  box.style.height = "auto";
  box.style.height = `${box.scrollHeight + 8}px`;
}

$("form").addEventListener("submit", (event) => {
  event.preventDefault();
  const question = $("question").value.trim();
  if (question.length >= 3 && !$("ask").disabled) ask(question);
});
$("question").addEventListener("input", fitQuestion);
$("question").addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    $("form").requestSubmit();
  }
});
$("examples").addEventListener("click", (event) => {
  if (event.target.tagName !== "BUTTON") return;
  $("question").value = event.target.textContent;
  fitQuestion();
  ask(event.target.textContent);
});
addEventListener("resize", fitQuestion);
document.fonts.ready.then(fitQuestion);

fetch("/articles")
  .then((response) => response.json())
  .then((list) => {
    articles = new Map(list.map((a) => [a.article, a])); // Map, kanundaki sırayı korur
    drawChapters();
    drawTitles();
    openChapter(3); // çalışma süreleri: en gündelik konular
  });
