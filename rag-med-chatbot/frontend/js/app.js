/**
 * app.js
 * ----------
 * Application entry point. Initializes everything on page load.
 */

import { setupEvents } from "./events.js";

window.addEventListener("DOMContentLoaded", () => {
  setupEvents();
});
