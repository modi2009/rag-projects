/**
 * events.js
 * ----------
 * Binds UI events (button clicks, keypress) to handlers.
 */

import { addMessage, clearInput } from "./ui.js";
import { sendMessageToBot } from "./api.js";

/**
 * Handle sending a message:
 *  - Get text
 *  - Add user bubble
 *  - Call API
 *  - Add bot bubble
 */
let isWaiting = false; // lock to prevent multiple sends
async function handleSend() {
  const input = document.getElementById("user-input");
  const text = input.value.trim();
  if (!text) return;

  addMessage(text, "user");
  clearInput();


  isWaiting = true; // lock until reply arrives
  setSendButtonState(false); // disable button

  try {
    const reply = await sendMessageToBot(text);
    addMessage(reply, "bot");
  } catch (err) {
    console.error("Error:", err);
    addMessage("⚠️ Server error. Please try again.", "bot");
  } finally {
    isWaiting = false;           // unlock even if error
    setSendButtonState(true);    // re-enable button
  }


}

/**
 * Set up all event listeners on page load.
 */
export function setupEvents() {
  const sendBtn = document.getElementById("send-btn");
  sendBtn.addEventListener("click", handleSend);

  // Allow pressing Enter to send
  document
    .getElementById("user-input")
    .addEventListener("keydown", (e) => {
      if (e.key === "Enter"  && !isWaiting) handleSend();
    });
}



/**
 * Enable or disable the Send button.
 * @param {boolean} enabled - true = enable, false = disable
 */
function setSendButtonState(enabled) {
  const btn = document.getElementById("send-btn");
  btn.disabled = !enabled;
  btn.classList.toggle("disabled", !enabled); // optional CSS styling
}
