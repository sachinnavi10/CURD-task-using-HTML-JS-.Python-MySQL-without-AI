const form = document.querySelector("#user-form");
const usersList = document.querySelector("#users-list");
const message = document.querySelector("#message");
const formTitle = document.querySelector("#form-title");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-button");
const passwordInput = document.querySelector("#password");
const passwordHelp = document.querySelector("#password-help");
let editingUserId = null;

if (window.location.protocol === "file:") {
  showMessage("Start the FastAPI server and open http://127.0.0.1:8000/ to use this page.", true);
  usersList.textContent = "The CRUD API is available only through the FastAPI server.";
  document.querySelector("#refresh-button").disabled = true;
} else {
  loadUsers();
}

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  if (!response.ok) {
    const result = await response.json().catch(() => ({}));
    throw new Error(result.detail || `Request failed (${response.status})`);
  }
  return response.status === 204 ? null : response.json();
}

function showMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

function resetForm() {
  form.reset();
  editingUserId = null;
  formTitle.textContent = "Add a user";
  submitButton.textContent = "Add user";
  cancelButton.hidden = true;
  passwordInput.required = true;
  passwordHelp.textContent = "At least 8 characters.";
}

async function loadUsers() {
  usersList.replaceChildren();
  try {
    const users = await request("/api/users");
    if (users.length === 0) {
      usersList.innerHTML = '<p class="empty-state">No users yet. Add one above.</p>';
      return;
    }

    for (const user of users) {
      const row = document.createElement("article");
      row.className = "user-row";

      const details = document.createElement("div");
      const name = document.createElement("p");
      name.className = "user-name";
      name.textContent = `${user.firstName} ${user.lastName}`;
      const email = document.createElement("p");
      email.className = "user-email";
      email.textContent = user.emailId;
      details.append(name, email);

      const actions = document.createElement("div");
      actions.className = "row-actions";
      const editButton = document.createElement("button");
      editButton.type = "button";
      editButton.className = "button-secondary";
      editButton.textContent = "Edit";
      editButton.addEventListener("click", () => beginEdit(user));
      const deleteButton = document.createElement("button");
      deleteButton.type = "button";
      deleteButton.className = "delete-button";
      deleteButton.textContent = "Delete";
      deleteButton.addEventListener("click", () => deleteUser(user));
      actions.append(editButton, deleteButton);
      row.append(details, actions);
      usersList.append(row);
    }
  } catch (error) {
    usersList.innerHTML = '<p class="empty-state">Could not load users. Check the server and MySQL connection.</p>';
    showMessage(error.message, true);
  }
}

function beginEdit(user) {
  editingUserId = user.id;
  form.elements.firstName.value = user.firstName;
  form.elements.lastName.value = user.lastName;
  form.elements.emailId.value = user.emailId;
  passwordInput.value = "";
  passwordInput.required = false;
  passwordHelp.textContent = "Leave blank to keep the current password.";
  formTitle.textContent = "Edit user";
  submitButton.textContent = "Save changes";
  cancelButton.hidden = false;
  showMessage("");
  form.scrollIntoView({ behavior: "smooth", block: "start" });
}

async function deleteUser(user) {
  if (!window.confirm(`Delete ${user.firstName} ${user.lastName}?`)) return;
  try {
    await request(`/api/users/${user.id}`, { method: "DELETE" });
    if (editingUserId === user.id) resetForm();
    showMessage("User deleted.");
    await loadUsers();
  } catch (error) {
    showMessage(error.message, true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (window.location.protocol === "file:") {
    showMessage("To save this user, open http://127.0.0.1:8000/ in your browser.", true);
    return;
  }

  const user = Object.fromEntries(new FormData(form));
  if (!user.password) delete user.password;

  try {
    if (editingUserId === null) {
      await request("/api/users", {
        method: "POST",
        body: JSON.stringify(user),
      });
      showMessage("User added.");
    } else {
      await request(`/api/users/${editingUserId}`, {
        method: "PUT",
        body: JSON.stringify(user),
      });
      showMessage("Changes saved.");
    }
    resetForm();
    await loadUsers();
  } catch (error) {
    showMessage(error.message, true);
  }
});

cancelButton.addEventListener("click", () => {
  resetForm();
  showMessage("");
});

document.querySelector("#refresh-button").addEventListener("click", loadUsers);
