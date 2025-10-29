const API_URL = "http://localhost:8000/rag";

const messagesContainer = document.getElementById("messagesContainer");
const welcomeMessage = document.getElementById("welcomeMessage");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const imageInput = document.getElementById("imageInput");
const imagePreviewContainer = document.getElementById("imagePreviewContainer");
const imagePreview = document.getElementById("imagePreview");
const sendBtn = document.getElementById("sendBtn");

let currentImage = null;

// Auto-resize textarea
messageInput.addEventListener("input", function () {
  this.style.height = "auto";
  this.style.height = Math.min(this.scrollHeight, 120) + "px";
});

// Handle Enter key (without Shift)
messageInput.addEventListener("keydown", function (e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    chatForm.dispatchEvent(new Event("submit"));
  }
});

// Handle image upload
imageInput.addEventListener("change", function (e) {
  const file = e.target.files[0];
  if (file) {
    currentImage = file;
    const reader = new FileReader();
    reader.onload = function (e) {
      imagePreview.src = e.target.result;
      imagePreviewContainer.style.display = "block";
    };
    reader.readAsDataURL(file);
  }
});

function clearImage() {
  currentImage = null;
  imageInput.value = "";
  imagePreviewContainer.style.display = "none";
  imagePreview.src = "";
}

function useSuggestion(text) {
  messageInput.value = text;
  messageInput.focus();
}

function addMessage(text, isUser, imageUrl = null) {
  if (welcomeMessage) {
    welcomeMessage.remove();
  }

  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${isUser ? "user" : "assistant"}`;

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.innerHTML = isUser
    ? '<svg width="20" height="20" viewBox="0 0 24 24" fill="white"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 3c1.66 0 3 1.34 3 3s-1.34 3-3 3-3-1.34-3-3 1.34-3 3-3zm0 14.2c-2.5 0-4.71-1.28-6-3.22.03-1.99 4-3.08 6-3.08 1.99 0 5.97 1.09 6 3.08-1.29 1.94-3.5 3.22-6 3.22z"/></svg>'
    : '<svg width="20" height="20" viewBox="0 0 24 24" fill="white"><path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-3 12H7c-.55 0-1-.45-1-1s.45-1 1-1h10c.55 0 1 .45 1 1s-.45 1-1 1zm0-3H7c-.55 0-1-.45-1-1s.45-1 1-1h10c.55 0 1 .45 1 1s-.45 1-1 1zm0-3H7c-.55 0-1-.45-1-1s.45-1 1-1h10c.55 0 1 .45 1 1s-.45 1-1 1z"/></svg>';

  const content = document.createElement("div");
  content.className = "message-content";

  if (imageUrl && isUser) {
    const img = document.createElement("img");
    img.src = imageUrl;
    img.className = "message-image";
    content.appendChild(img);
  }

  const textNode = document.createElement("div");
  textNode.textContent = text;
  content.appendChild(textNode);

  messageDiv.appendChild(avatar);
  messageDiv.appendChild(content);

  messagesContainer.appendChild(messageDiv);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function showTyping() {
  const typingDiv = document.createElement("div");
  typingDiv.className = "message assistant";
  typingDiv.id = "typingIndicator";

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.innerHTML =
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="white"><path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-3 12H7c-.55 0-1-.45-1-1s.45-1 1-1h10c.55 0 1 .45 1 1s-.45 1-1 1zm0-3H7c-.55 0-1-.45-1-1s.45-1 1-1h10c.55 0 1 .45 1 1s-.45 1-1 1zm0-3H7c-.55 0-1-.45-1-1s.45-1 1-1h10c.55 0 1 .45 1 1s-.45 1-1 1z"/></svg>';

  const content = document.createElement("div");
  content.className = "message-content";

  const typing = document.createElement("div");
  typing.className = "typing-indicator";
  typing.innerHTML =
    '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';

  content.appendChild(typing);
  typingDiv.appendChild(avatar);
  typingDiv.appendChild(content);

  messagesContainer.appendChild(typingDiv);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function hideTyping() {
  const typing = document.getElementById("typingIndicator");
  if (typing) typing.remove();
}

chatForm.addEventListener("submit", async function (e) {
  e.preventDefault();

  const message = messageInput.value.trim();
  console.log("User message:", message);
  const imageFile = currentImage;

  if (!message && !imageFile) return;

  // Display user message
  const imageDataUrl = imageFile ? imagePreview.src : null;
  addMessage(message || "📷 [Image uploaded]", true, imageDataUrl);

  // Clear inputs
  messageInput.value = "";
  messageInput.style.height = "auto";
  clearImage();

  // Show typing indicator
  showTyping();
  sendBtn.disabled = true;

  // Prepare request
  const formData = new FormData();
  console.log("Preparing form data:", { message, imageFile });
  if (message) formData.append("query", message);
  if (imageFile) formData.append("image", imageFile);
  console.log("Sending request to:", API_URL);
  for (const [key, value] of formData.entries()) {
    console.log(key, value);
  }
  try {
    const response = await fetch(API_URL, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status}`);
    }

    const data = await response.json();

    hideTyping();
    addMessage(data.answer, false);
  } catch (error) {
    hideTyping();
    addMessage(
      "❌ Sorry, I couldn't process your request. Make sure the backend is running at " +
        API_URL,
      false
    );
    console.error("Error:", error);
  } finally {
    sendBtn.disabled = false;
  }
});
