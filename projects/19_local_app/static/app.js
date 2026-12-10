// Front end of the notes app: talks to the JSON API with fetch().
const form = document.getElementById("note-form");
const textArea = document.getElementById("note-text");
const saveButton = document.getElementById("save-button");
const message = document.getElementById("message");
const list = document.getElementById("notes");

function showMessage(text, isError = false) {
  message.textContent = text;
  message.className = isError ? "error" : "";
}

// 400 and 404 carry a message for the user; 500 only says the server failed
async function errorText(response) {
  if (response.status >= 500) {
    return "Server error. If it happens again, restart the app.";
  }
  const data = await response.json().catch(() => ({}));
  return data.error || `Unexpected answer (${response.status}).`;
}

function renderNote(note) {
  const item = document.createElement("li");
  const text = document.createElement("p");
  text.className = "text";
  text.textContent = note.text; // textContent: the note is never read as HTML
  const meta = document.createElement("div");
  meta.className = "meta";
  meta.textContent = new Date(note.created_at).toLocaleString();
  const deleteButton = document.createElement("button");
  deleteButton.type = "button";
  deleteButton.textContent = "Delete";
  deleteButton.addEventListener("click", () => deleteNote(note.id, item));
  meta.append(deleteButton);
  item.append(text, meta);
  return item;
}

async function loadNotes() {
  try {
    const response = await fetch("/api/notes");
    if (!response.ok) {
      showMessage(await errorText(response), true);
      return;
    }
    const data = await response.json();
    list.replaceChildren(...data.notes.map(renderNote));
  } catch {
    showMessage("The server does not answer. Is the app running?", true);
  }
}

async function deleteNote(id, item) {
  try {
    const response = await fetch(`/api/notes/${encodeURIComponent(id)}`, { method: "DELETE" });
    if (!response.ok) {
      showMessage(await errorText(response), true);
      return;
    }
    item.remove();
    showMessage("Note deleted.");
  } catch {
    showMessage("The server does not answer. Is the app running?", true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = textArea.value.trim();
  // Checked here for a quick answer; the server checks again anyway
  if (!text) {
    showMessage("The note cannot be empty.", true);
    return;
  }
  saveButton.disabled = true;
  saveButton.textContent = "Saving…";
  try {
    const response = await fetch("/api/notes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (!response.ok) {
      showMessage(await errorText(response), true);
      return;
    }
    const data = await response.json();
    list.prepend(renderNote(data.note));
    textArea.value = "";
    showMessage("Note saved.");
  } catch {
    showMessage("The server does not answer. Is the app running?", true);
  } finally {
    saveButton.disabled = false;
    saveButton.textContent = "Save";
  }
});

loadNotes();
