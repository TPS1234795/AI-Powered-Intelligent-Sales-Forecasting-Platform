
import { useEffect, useState } from "react";
import { api } from "./api";

import {
  Icon,
  ThemeToggle,
  Toast,
  EmptyState,
  ErrorState,
  Skeleton,
  useTheme,
} from "./components/ui";

import { Dashboard } from "./components/Dashboard";
import LeadsPage from "./components/LeadsPage";
import LeadWorkspace from "./components/LeadWorkspace";
import LeadForm from "./components/LeadForm";
import OutreachStudio from "./components/OutreachStudio";
import OpportunityRadar from "./components/OpportunityRadar";
import AnalyticsPage from "./components/AnalyticsPage";
import SalesForecastPage from "./components/SalesForecastPage";
import SettingsPage from "./components/SettingsPage";

// =====================================================
// NAVIGATION
// =====================================================

const NAV = [
  { id: "command", label: "Command Center", icon: "grid" },
  { id: "leads", label: "Leads", icon: "users" },
  { id: "outreach", label: "Outreach Studio", icon: "mail" },
  { id: "radar", label: "Opportunity Radar", icon: "radar" },
  { id: "analytics", label: "Analytics", icon: "chart" },
  { id: "sales-intelligence", label: "Sales Forecasting", icon: "chart" },
  { id: "settings", label: "Settings", icon: "settings" },
];

// =====================================================
// MAIN APPLICATION
// =====================================================

export default function App() {
  const [page, setPage] = useState("command");
  const [theme, setTheme] = useTheme();
  const [collapsed, setCollapsed] = useState(false);

  // Application data
  const [leads, setLeads] = useState([]);
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [model, setModel] = useState(null);
  const [stages, setStages] = useState([]);

  // Selected lead
  const [selectedId, setSelectedId] = useState(null);
  const [intel, setIntel] = useState(null);

  // Search and filters
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");

  // UI states
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [training, setTraining] = useState(false);
  const [form, setForm] = useState(null);
  const [toast, setToast] = useState(null);
  const [pendingSignal, setPendingSignal] = useState(null);

  // Menus and notifications
  const [menu, setMenu] = useState("");
  const [notifications, setNotifications] = useState([]);

  const notify = (message, kind = "success") => {
    setToast({ message, kind });
  };

  // =====================================================
  // REFRESH APPLICATION DATA
  // =====================================================

  async function refresh() {
    setLoading(true);
    setLoadError("");

    try {
      const [list, s, a, m, ss] = await Promise.all([
        api.listLeads(),
        api.stats(),
        api.outreachAnalytics(),
        api.getModelInfo(),
        api.stages(),
      ]);

      setLeads(list);
      setStats(s);
      setAnalytics(a);
      setModel(m);
      setStages(ss);

      setNotifications(
        a.sent
          ? [
              {
                id: "sent",
                text: `${a.sent} outreach email${
                  a.sent === 1 ? "" : "s"
                } sent`,
                time: "Outreach activity",
              },
            ]
          : []
      );
    } catch (e) {
      setLoadError(e.message);
      notify(e.message, "error");
    } finally {
      setLoading(false);
    }
  }

  // Load data when application starts
  useEffect(() => {
    refresh();
  }, []);

  // =====================================================
  // SELECTED LEAD INTELLIGENCE
  // =====================================================

  useEffect(() => {
    if (selectedId) {
      api
        .getIntelligence(selectedId)
        .then(setIntel)
        .catch(() => setIntel(null));
    } else {
      setIntel(null);
    }
  }, [selectedId]);

  const selected =
    leads.find((lead) => lead.lead_id === selectedId) || null;

  // =====================================================
  // NAVIGATION HELPERS
  // =====================================================

  const openLead = (lead) => {
    setSelectedId(lead.lead_id);
    setPage("workspace");
  };

  function submitSearch(e) {
    e.preventDefault();
    setQuery(search);
    setPage("leads");
  }

  // =====================================================
  // CREATE AND UPDATE LEADS
  // =====================================================

  async function saveLead(data) {
    try {
      let result;

      if (form === "edit") {
        result = await api.updateLead(selectedId, data);
      } else {
        result = await api.createLead(data);
      }

      setForm(null);

      await refresh();

      if (form !== "edit") {
        setSelectedId(result.lead_id);
      }

      notify(
        form === "edit" ? "Lead updated" : "Lead created"
      );
    } catch (e) {
      notify(e.message, "error");
    }
  }

  // =====================================================
  // DELETE LEAD
  // =====================================================

  async function removeLead() {
    if (
      !selected ||
      !window.confirm(
        `Delete ${selected.company_name}? This cannot be undone.`
      )
    ) {
      return;
    }

    try {
      await api.deleteLead(selected.lead_id);

      setSelectedId(null);

      await refresh();

      notify("Lead deleted");
    } catch (e) {
      notify(e.message, "error");
    }
  }

  // =====================================================
  // UPDATE LEAD STAGE
  // =====================================================

  async function changeStage(lead_status) {
    try {
      await api.updateLead(selected.lead_id, {
        ...selected,
        lead_status,
      });

      await refresh();

      notify("Stage updated");
    } catch (e) {
      notify(e.message, "error");
    }
  }

  // =====================================================
  // CSV IMPORT
  // =====================================================

  async function importCsv(file) {
    try {
      const result = await api.importCsv(file);

      await refresh();

      notify(
        `Imported ${result.imported} leads${
          result.skipped.length
            ? `; skipped ${result.skipped.length}`
            : ""
        }`
      );
    } catch (e) {
      notify(e.message, "error");
    }
  }

  // =====================================================
  // TRAIN ML MODEL
  // =====================================================

  async function trainModel(source) {
    setTraining(true);

    try {
      const next = await api.trainModel(source);

      setModel(next);

      notify("Lead scoring model trained");
    } catch (e) {
      notify(e.message, "error");
    } finally {
      setTraining(false);
    }
  }

  // =====================================================
  // ACTIVE PAGE
  // =====================================================

  const activePage =
    page === "workspace" ? "leads" : page;

  const pageName =
    NAV.find((n) => n.id === activePage)?.label ||
    "Lead Workspace";

  // =====================================================
  // APPLICATION UI
  // =====================================================

  return (
    <div className={`app-shell ${collapsed ? "is-collapsed" : ""}`}>

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand-row">
          <button
            className="brand"
            onClick={() => setPage("command")}
            aria-label="SalesGenie Command Center"
          >
            <span className="brand-mark">s</span>

            <span className="brand-text">
              <b>salesgenie</b>
              <small>INTELLIGENCE WORKSPACE</small>
            </span>
          </button>

          <button
            className="collapse-button"
            onClick={() => setCollapsed(!collapsed)}
            aria-label={
              collapsed
                ? "Expand navigation"
                : "Collapse navigation"
            }
          >
            <Icon name="chevron" size={15} />
          </button>
        </div>

        <div className="workspace-select">
          <span className="workspace-initial">S</span>

          <span>
            <b>Sales workspace</b>
            <small>Growth team</small>
          </span>

          <span className="workspace-caret">⌄</span>
        </div>

        <span className="nav-heading">WORKSPACE</span>

        <nav className="nav-list" aria-label="Main navigation">
          {NAV.map((item) => (
            <button
              key={item.id}
              className={`nav-link ${
                activePage === item.id ? "active" : ""
              }`}
              onClick={() => {
                setPage(item.id);
                setMenu("");
              }}
              title={collapsed ? item.label : undefined}
            >
              <Icon name={item.icon} />

              <span>{item.label}</span>

              {item.id === "radar" && (
                <i className="nav-count">
                  {leads.filter((l) => l.notes).length || "0"}
                </i>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-spacer" />

        <div className="sidebar-plan">
          <span className="plan-icon">
            <Icon name="spark" size={16} />
          </span>

          <b>SalesGenie AI</b>

          <p>Signals into smarter conversations.</p>

          <button onClick={() => setPage("settings")}>
            Workspace settings
            <Icon name="arrow" size={14} />
          </button>
        </div>

        <button
          className="profile-button"
          onClick={() =>
            setMenu(menu === "user" ? "" : "user")
          }
        >
          <span className="avatar">AM</span>

          <span>
            <b>Alex Morgan</b>
            <small>Sales team</small>
          </span>

          <Icon name="more" size={18} />
        </button>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-shell">

        {/* TOP HEADER */}
        <header className="topbar">

          <div className="mobile-brand">
            <span className="brand-mark">s</span>
            <b>salesgenie</b>
          </div>

          <div className="breadcrumbs">
            <span>Workspace</span>
            <b>/</b>
            <strong>{pageName}</strong>
          </div>

          <div className="top-actions">

            <form
              className="global-search"
              onSubmit={submitSearch}
            >
              <Icon name="search" size={16} />

              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search leads, companies…"
                aria-label="Search leads"
              />

              <kbd>↵</kbd>
            </form>

            <ThemeToggle
              theme={theme}
              onChange={setTheme}
            />

            <button
              className={`top-icon ${
                menu === "notifications" ? "pressed" : ""
              }`}
              aria-label="Notifications"
              onClick={() =>
                setMenu(
                  menu === "notifications"
                    ? ""
                    : "notifications"
                )
              }
            >
              <Icon name="bell" size={17} />

              {notifications.length > 0 && <i />}
            </button>

            <span className="top-divider" />

            <button
              className="top-avatar"
              onClick={() =>
                setMenu(menu === "user" ? "" : "user")
              }
              aria-label="Open user menu"
            >
              AM
            </button>
          </div>

          {/* POPOVER */}
          {menu && (
            <div
              className="popover"
              role="dialog"
              aria-label={
                menu === "notifications"
                  ? "Notifications"
                  : "User menu"
              }
            >
              {menu === "notifications" ? (
                <>
                  <div className="popover-head">
                    <b>Notifications</b>

                    <button
                      onClick={() => setNotifications([])}
                    >
                      Clear
                    </button>
                  </div>

                  {notifications.length ? (
                    notifications.map((n) => (
                      <p
                        className="notification-row"
                        key={n.id}
                      >
                        <Icon name="mail" size={15} />

                        <span>
                          {n.text}
                          <small>{n.time}</small>
                        </span>
                      </p>
                    ))
                  ) : (
                    <p className="popover-empty">
                      You’re all caught up.
                    </p>
                  )}
                </>
              ) : (
                <>
                  <b>Alex Morgan</b>

                  <small className="popover-email">
                    Sales workspace
                  </small>

                  <button
                    className="popover-action"
                    onClick={() => {
                      setPage("settings");
                      setMenu("");
                    }}
                  >
                    Settings
                    <Icon name="arrow" size={14} />
                  </button>
                </>
              )}
            </div>
          )}
        </header>

        {/* PAGE CONTENT */}
        <div className="page-content">

          {loading && leads.length === 0 ? (
            <Skeleton rows={8} />
          ) : loadError && leads.length === 0 ? (
            <ErrorState
              message={loadError}
              retry={refresh}
            />
          ) : (
            <>
              {/* COMMAND CENTER */}
              {page === "command" && (
                <Dashboard
                  stats={stats}
                  leads={leads}
                  analytics={analytics}
                  model={model}
                  onNavigate={setPage}
                  onOpenLead={openLead}
                  onUseSignal={(signal) => {
                    setSelectedId(signal.leadId);
                    setPendingSignal(signal);
                    setPage("outreach");
                  }}
                />
              )}

              {/* LEADS */}
              {page === "leads" && (
                <LeadsPage
                  leads={leads}
                  stages={stages}
                  loading={loading}
                  query={query}
                  onQuery={setQuery}
                  status={status}
                  onStatus={setStatus}
                  onAdd={() => setForm("new")}
                  onImport={importCsv}
                  onOpenLead={openLead}
                />
              )}

              {/* LEAD WORKSPACE */}
              {page === "workspace" && (
                <LeadWorkspace
                  lead={selected}
                  intel={intel}
                  model={model}
                  stages={stages}
                  onBack={() => setPage("leads")}
                  onEdit={() => setForm("edit")}
                  onDelete={removeLead}
                  onStage={changeStage}
                  onOutreach={() => setPage("outreach")}
                  onAnalyze={async () => {
                    if (!selectedId) return;

                    try {
                      setIntel(
                        await api.analyzeLead(selectedId)
                      );

                      await refresh();

                      notify("Analysis updated");
                    } catch (e) {
                      notify(e.message, "error");
                    }
                  }}
                  notify={notify}
                  refresh={refresh}
                />
              )}

              {/* OUTREACH STUDIO */}
              {page === "outreach" && (
                <OutreachStudio
                  lead={selected}
                  signal={pendingSignal}
                  notify={(m, e) =>
                    notify(m, e ? "error" : "success")
                  }
                  refresh={refresh}
                />
              )}

              {/* OPPORTUNITY RADAR */}
              {page === "radar" && (
                <OpportunityRadar
                  leads={leads}
                  onOpenLead={openLead}
                  onUse={(signal) => {
                    setSelectedId(signal.leadId);
                    setPendingSignal(signal);
                    setPage("outreach");
                  }}
                />
              )}

              {/* ANALYTICS */}
              {page === "analytics" && (
                <AnalyticsPage
                  stats={stats}
                  analytics={analytics}
                  leads={leads}
                  model={model}
                />
              )}

              {/* MILESTONE 4: SALES FORECASTING & STRATEGIC INTELLIGENCE */}
              {page === "sales-intelligence" && <SalesForecastPage leads={leads} />}

              {/* SETTINGS */}
              {page === "settings" && (
                <SettingsPage
                  theme={theme}
                  onThemeChange={setTheme}
                  model={model}
                  onTrain={trainModel}
                  training={training}
                />
              )}

              {/* UNKNOWN PAGE */}
              {![
                "command",
                "leads",
                "workspace",
                "outreach",
                "radar",
                "analytics",
                "sales-intelligence",
                "settings",
              ].includes(page) && (
                <EmptyState
                  title={`${pageName} is unavailable`}
                  detail="Choose a page from the navigation."
                />
              )}
            </>
          )}
        </div>

        {/* FOOTER */}
        <footer className="app-footer">
          <span>SALES INTELLIGENCE, MADE HUMAN.</span>

          <span>
            SalesGenie AI <i>·</i> MILESTONE 2
          </span>
        </footer>
      </main>

      {/* LEAD FORM */}
      {form && (
        <LeadForm
          lead={form === "edit" ? selected : null}
          stages={stages}
          onSave={saveLead}
          onClose={() => setForm(null)}
        />
      )}

      {/* TOAST */}
      <Toast
        toast={toast}
        onClose={() => setToast(null)}
      />
    </div>
  );
}
