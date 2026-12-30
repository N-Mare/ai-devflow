"use strict";

const part = id => document.getElementById(id);
const title = part("title"), body = part("body"), labels = part("tags");
const search = part("query"), filter = part("filter");
const menu = part("menu"), statusText = part("status");
const fields = [title, labels, body];
let notes = [], selected = null, busy = false, dirty = false, ready = false;

function switchScreen(showList) {
  document.body.classList.toggle("open", showList);
  if (showList) search.focus();
}

function warn(text) {
  part("message").textContent = text;
  part("message").hidden = !text;
  if (text) switchScreen(false);
}

async function request(path, method = "GET", payload) {
  let response;
  try {
    response = await fetch(path, {
      method,
      headers: {"X-Notebook": "1", "Content-Type": "application/json"},
      body: payload === undefined ? undefined : JSON.stringify(payload)
    });
  } catch {
    throw Error("无法访问本地服务。请恢复连接后重试。");
  }
  const result = await response.json();
  if (!response.ok) throw Error(result.error || "请求未完成，请稍后再试。");
  return result;
}

function updateButtons() {
  part("save").disabled = busy || !ready || !dirty;
  part("delete").disabled = busy || !ready || !selected;
  for (const id of ["new", "import", "export", "editTags"]) {
    part(id).disabled = busy || !ready;
  }
  fields.forEach(f => { f.readOnly = busy || !ready; });
  part("length").textContent = Array.from(body.value.trim()).length + " 字";
}

async function perform(task) {
  if (busy) return;
  busy = true;
  updateButtons();
  warn("");
  try {
    await task();
  } catch (error) {
    warn(error.message || "操作失败，输入已保留。");
  } finally {
    busy = false;
    updateButtons();
  }
}

function content() {
  return {
    title: title.value.trim(),
    body: body.value,
    tags: [...new Set(labels.value.split(/[,，]/u).map(s => s.trim()).filter(Boolean))]
  };
}

function drawTags() {
  const editButton = part("editTags");
  editButton.replaceChildren();
  for (const tag of content().tags) {
    const element = document.createElement("span");
    element.textContent = "# " + tag;
    editButton.append(element);
  }
  editButton.append(editButton.children.length ? "＋" : "＋ 添加标签");
}

function beginEditingTags(active) {
  part("editTags").hidden = active;
  labels.hidden = !active;
  if (active) labels.focus();
  else drawTags();
}

function displayDate(item, short) {
  const date = new Date(item.updated);
  if (short) return (date.getMonth() + 1) + "月" + date.getDate() + "日";
  return date.toLocaleDateString("zh-CN", {year: "numeric", month: "long", day: "numeric"});
}

function renderList() {
  const query = search.value.trim().toLocaleLowerCase();
  const list = part("notes");
  const current = notes.filter(note =>
    (!filter.value || note.tags.includes(filter.value)) &&
    [note.title, note.body, ...note.tags].some(text => text.toLocaleLowerCase().includes(query))
  );
  part("count").textContent = "笔记  " + current.length;
  list.replaceChildren();
  if (!current.length) {
    const message = document.createElement("p");
    message.textContent = notes.length ? "没有匹配的笔记。试试其他关键词或标签。" : "这里还没有笔记。";
    list.append(message);
  }
  for (const note of current) {
    const row = document.createElement("button");
    const heading = document.createElement("b");
    heading.textContent = note.title;
    const time = document.createElement("time");
    time.textContent = displayDate(note, true);
    const first = document.createElement("small");
    first.textContent = note.body.replace(/\s+/gu, " ").trim().slice(0, 90) || "暂无正文";
    row.append(heading, time, first);
    row.setAttribute("aria-current", String(note.id === selected?.id));
    row.onclick = () => {
      if (busy) return;
      if (note.id !== selected?.id) {
        if (!canDiscard()) return;
        choose(note);
      }
      switchScreen(false);
      title.focus();
    };
    list.append(row);
  }
}

function choose(note) {
  selected = note || null;
  title.value = note?.title || "";
  body.value = note?.body || "";
  body.scrollTop = 0;
  labels.value = note?.tags.join("，") || "";
  part("date").textContent = note ? displayDate(note, false) : "新笔记";
  beginEditingTags(false);
  dirty = false;
  warn("");
  statusText.textContent = note ? "已保存到本机" : "输入标题和正文开始记录";
  renderList();
  updateButtons();
}

function setItems(items, selectId) {
  notes = items;
  ready = true;
  search.value = "";
  filter.replaceChildren(new Option("全部标签", ""));
  const tags = new Set(notes.flatMap(note => note.tags));
  Array.from(tags).sort((a, b) => a.localeCompare(b, "zh-CN"))
    .forEach(t => filter.add(new Option(t, t)));
  choose(notes.find(n => n.id === selectId) || notes[0]);
  part("notes").scrollTop = 0;
}

function canDiscard() {
  return !dirty || confirm("当前笔记有未保存的内容，确定放弃这些修改？");
}

function save() {
  if (part("save").disabled) return;
  const draft = content();
  if (!draft.title) {
    warn("请先填写标题，当前正文已保留。");
    title.focus();
    return;
  }
  perform(async () => {
    const note = selected
      ? await request("/api/notes/" + selected.id, "PUT", {...draft, revision: selected.revision})
      : await request("/api/notes", "POST", draft);
    setItems([note, ...notes.filter(n => n.id !== note.id)], note.id);
  });
}

part("new").onclick = () => {
  if (!canDiscard()) return;
  choose(null);
  switchScreen(false);
  title.focus();
};

fields.forEach(field => {
  field.oninput = () => {
    dirty = true;
    statusText.textContent = "有修改尚未保存";
    updateButtons();
  };
});
part("save").onclick = save;
part("editTags").onclick = () => beginEditingTags(true);
labels.onblur = () => beginEditingTags(false);
labels.onkeydown = e => {
  if (e.key === "Enter" && !e.isComposing) body.focus();
};

part("delete").onclick = () => {
  if (!selected || !confirm("永久删除《" + selected.title + "》？当前修改也会一起丢弃。")) return;
  perform(async () => {
    await request("/api/notes/" + selected.id, "DELETE", {revision: selected.revision});
    setItems(notes.filter(n => n.id !== selected.id));
    statusText.textContent = "笔记已删除";
  });
};

part("export").onclick = () => {
  if (dirty && !confirm("仅导出已保存的版本，仍要继续？")) return;
  perform(async () => {
    const data = await request("/api/export");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([JSON.stringify(data)], {type:"application/json"}));
    link.download = "澄笺-" + new Date().toISOString().slice(0, 10) + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  });
};
part("import").onclick = () => {
  if (!canDiscard()) return;
  part("file").click();
};
part("file").onchange = () => {
  const file = part("file").files[0];
  part("file").value = "";
  if (!file) return;
  perform(async () => {
    if (file.size > 4 * 1024 * 1024) throw Error("请选择 4 MiB 以内的 JSON 备份。");
    let backup;
    try { backup = JSON.parse(await file.text()); }
    catch { throw Error("无法读取备份，请检查 JSON 文件。"); }
    if (!Array.isArray(backup?.notes)) throw Error("备份中缺少笔记列表。");
    if (!confirm("从备份合并 " + backup.notes.length + " 篇笔记？内容相同的记录会跳过。")) return;
    const result = await request("/api/import", "POST", backup);
    setItems(await request("/api/notes"));
    switchScreen(false);
    statusText.textContent = "本次导入 " + result.inserted + " 篇";
  });
};

menu.onclick = () => switchScreen(true);
part("hideShelf").onclick = () => switchScreen(false);
filter.onchange = renderList;
search.oninput = renderList;
window.addEventListener("beforeunload", e => {
  if (dirty) {
    e.preventDefault();
    e.returnValue = "";
  }
});
document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
    e.preventDefault();
    if (!getComputedStyle(part("editor")).display.includes("none")) save();
  }
  if (e.key === "Escape" && document.body.classList.contains("open")) switchScreen(false);
});

perform(async () => setItems(await request("/api/notes")));
