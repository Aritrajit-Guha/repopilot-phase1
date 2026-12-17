/// <reference types="vite/client" />

import type { RepoPilotApi } from "../../../preload";

declare global {
  interface Window {
    repoPilot: RepoPilotApi;
  }
}
