import React from "react";
import { createRoot } from "react-dom/client";
import App from "./components/Account.jsx";
import WorkspaceMotion from "./components/WorkspaceMotion.jsx";
import "@fontsource-variable/dm-sans";
import "./styles.css";
import "./milestone/workspace.css";
import "./milestone/chart-colors.css";
import "./milestone/phone.css";

import "./sales.css";
import "./charts.css";
import "./workspace-upgrade.css";
import "./components/workspace-dialogs.css";
import { TextSizeProvider } from "./components/Accessibility";
import "./accessibility.css";

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <TextSizeProvider><App /></TextSizeProvider>
    <WorkspaceMotion />
  </React.StrictMode>
);
