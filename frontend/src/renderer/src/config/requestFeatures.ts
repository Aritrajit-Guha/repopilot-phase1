/**
 * Frontend switches for optional fields in the future LangGraph request.
 *
 * MODEL_SELECTION_ENABLED also controls whether the model picker is shown.
 * Enable it after the backend accepts a `model` object in its request.
 *
 * SESSION_ID_ENABLED controls whether `session_id` is added to the request.
 * Enable it after the backend accepts and uses session IDs.
 */
export const REQUEST_FEATURES = {
  MODEL_SELECTION_ENABLED: false,
  SESSION_ID_ENABLED: false
} as const;
