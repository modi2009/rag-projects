/**
 * Send a user message to the backend Flask API.
 * @param {string} message - The user's question.
 * @returns {Promise<string>} Bot's answer.
 */
export async function sendMessageToBot(message) {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });

  if (!response.ok) {
    throw new Error("Server error");
  }

  const data = await response.json();
  return data.reply;
}
