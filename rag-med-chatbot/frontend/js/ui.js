/**
 * ui.js
 * ----------
 * Handles all updates to the page: adding messages, scrolling, clearing input, etc.
 */

/**
 * Add a new message bubble to the chat.
 * @param {string} text - The content of the message.
 * @param {"user"|"bot"} sender - Who sent the message.
 */
export function addMessage(text, sender = "bot") {
  const chatBox = document.getElementById("chat-box");

  // wrapper div
  const message = document.createElement("div");
  message.classList.add("message", sender);

  // bubble div
  const bubble = document.createElement("div");
  bubble.classList.add("bubble");
  bubble.innerText = text;

  // append bubble inside wrapper
  message.appendChild(bubble);
  chatBox.appendChild(message);

  // scroll to bottom
  chatBox.scrollTop = chatBox.scrollHeight;
}


/**
 * Clear the user input field.
 */
export function clearInput() {
  document.getElementById("user-input").value = "";
}
