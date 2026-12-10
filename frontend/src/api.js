
const BASE = import.meta.env.VITE_API_URL || "/api";

async function request(path, options = {}) {
  const isForm = options.body instanceof FormData;

  const headers = {
    ...(options.headers || {}),
  };

  if (!isForm) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(BASE + path, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = res.statusText;

    try {
      const body = await res.json();

      message =
        typeof body.detail === "string"
          ? body.detail
          : JSON.stringify(body.detail);
    } catch {
      // Keep the default status message.
    }

    throw new Error(message);
  }

  return res.status === 204 ? null : res.json();
}

export const api = {

  // =====================================================
  // MILESTONE 1: BASIC APIs
  // =====================================================

  stages: () =>
    request("/stages"),

  stats: () =>
    request("/stats"),

  listLeads: (q = "", status = "") =>
    request(
      `/leads?${new URLSearchParams({
        ...(q && { q }),
        ...(status && { status }),
      })}`
    ),

  createLead: (data) =>
    request("/leads", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  updateLead: (id, data) =>
    request(`/leads/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),

  deleteLead: (id) =>
    request(`/leads/${id}`, {
      method: "DELETE",
    }),

  getIntelligence: (id) =>
    request(`/leads/${id}/intelligence`),

  analyzeLead: (id) =>
    request(`/leads/${id}/analyze`, {
      method: "POST",
    }),

  importCsv: (file) => {
    const form = new FormData();
    form.append("file", file);

    return request("/leads/import", {
      method: "POST",
      body: form,
    });
  },

  // =====================================================
  // MILESTONE 2: ML SCORING AND QUALIFICATION
  // =====================================================

  getModelInfo: () =>
    request("/scoring/model"),

  model: () =>
    request("/scoring/model"),

  trainModel: (source = "auto") =>
    request("/scoring/train", {
      method: "POST",
      body: JSON.stringify({ source }),
    }),

  getQualification: (id) =>
    request(`/leads/${id}/qualification`),

  qualification: (id) =>
    request(`/leads/${id}/qualification`),

  // =====================================================
  // MILESTONE 2: AI OUTREACH
  // =====================================================

  generateOutreach: (id, data = {}) =>
    request(`/leads/${id}/outreach/generate`, {
      method: "POST",
      body: JSON.stringify(data),
    }),

  editOutreach: (campaignId, data) =>
    request(`/outreach/${campaignId}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),

  sendOutreach: (campaignId) =>
    request(`/outreach/${campaignId}/send`, {
      method: "POST",
    }),

  getOutreach: (campaignId) =>
    request(`/outreach/${campaignId}`),

  // =====================================================
  // MILESTONE 2: ENGAGEMENT TRACKING
  // =====================================================

  getEngagement: (leadId) =>
    request(`/leads/${leadId}/engagement`),

  engagement: (leadId) =>
    request(`/leads/${leadId}/engagement`),

  getRecommendation: (leadId) =>
    request(`/leads/${leadId}/recommendation`),

  recommendation: (leadId) =>
    request(`/leads/${leadId}/recommendation`),

  trackEvent: (leadId, data) =>
    request(`/leads/${leadId}/events`, {
      method: "POST",
      body: JSON.stringify(data),
    }),

  recordEvent: (leadId, type, campaignId) =>
    request(`/leads/${leadId}/events`, {
      method: "POST",
      body: JSON.stringify({
        event_type: type,
        ...(campaignId != null && {
          campaign_id: campaignId,
        }),
      }),
    }),

  // =====================================================
  // MILESTONE 2: OUTREACH CAMPAIGN HISTORY
  // =====================================================

  outreachCampaigns: (leadId) =>
    request(`/leads/${leadId}/outreach/campaigns`),

  // =====================================================
  // MILESTONE 2: OUTREACH ANALYTICS
  // =====================================================

  outreachAnalytics: () =>
    request("/outreach/analytics"),

  // =====================================================
  // MILESTONE 3: CONVERSATION INTELLIGENCE
  // =====================================================

  conversations: () => request("/conversations"),

  capabilities: () => request("/conversations/capabilities"),

  summarize: (data) => request("/conversations/summarize", {
    method: "POST",
    body: JSON.stringify(data),
  }),
  predictDealFromConversation: (data) => request("/conversations/predict-deal", {
    method: "POST",
    body: JSON.stringify(data),
  }),

  transcribe: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/conversations/transcribe", {
      method: "POST",
      body: form,
    });
  },

  meetingDraft: (conversationId) =>
    request(`/conversations/${conversationId}/followup`),

  // MILESTONE 4: SALES FORECASTING & BUSINESS INTELLIGENCE
  salesForecast: (months = 6) =>
    request(`/dashboard/forecast?months=${months}`),
  revenueForecast: (months = 6) =>
    request(`/dashboard/revenue-forecast?months=${months}`),
  salesAnalysis: () =>
    request("/dashboard/analytics"),
  strategicInsights: () =>
    request("/dashboard/insights"),
  salesDashboardOverview: (months = 6) =>
    request(`/dashboard/overview?months=${months}`),

};
