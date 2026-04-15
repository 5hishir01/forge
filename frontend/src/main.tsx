import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import App from "./App";
import "./style.css";

const rootElement = document.querySelector<HTMLDivElement>("#app");
if (!rootElement) {
  throw new Error("Missing root element #app");
}

createRoot(rootElement).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
