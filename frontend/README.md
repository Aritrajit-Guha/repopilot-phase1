# RepoPilot — Phase 1

Electron + React desktop shell for a local-first AI software engineering agent.

## Requirements

- Node.js 20.19+ or 22.12+
- npm

## Run locally

```bash
npm install
npm run dev
```

## Build

```bash
npm run build
```

## Phase 1 scope

- Electron desktop window
- React renderer
- Secure preload bridge with `contextIsolation`
- Native local-directory picker
- Selected repository path displayed in the UI

## Security decisions

- Renderer has no Node.js integration.
- Context isolation is enabled.
- Renderer accesses only the narrow `window.repoPilot.selectRepository()` API.
- Directory selection is performed by Electron's native dialog.
- No arbitrary filesystem read/write or shell execution is exposed yet.

## Next milestone

Add a local Python FastAPI service and a narrowly scoped repository-inspection API. Do not expose arbitrary shell execution to the renderer.
