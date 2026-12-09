/* global window */
(function () {
  const TOKEN_KEY = "cobsquay_token";
  const NAME_KEY = "cobsquay_display";

  function readToken() {
    return window.localStorage.getItem(TOKEN_KEY) || "";
  }

  function writeSession(token, displayName) {
    window.localStorage.setItem(TOKEN_KEY, token);
    window.localStorage.setItem(NAME_KEY, displayName || "");
  }

  function clearSession() {
    window.localStorage.removeItem(TOKEN_KEY);
    window.localStorage.removeItem(NAME_KEY);
  }

  async function request(path, options) {
    const opts = options || {};
    const headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    const token = readToken();
    if (token) {
      headers.Authorization = "Bearer " + token;
    }
    const res = await fetch(path, {
      method: opts.method || "GET",
      headers,
      body: opts.body ? JSON.stringify(opts.body) : undefined,
    });
    const text = await res.text();
    let data = {};
    if (text) {
      try {
        data = JSON.parse(text);
      } catch (e) {
        data = { raw: text };
      }
    }
    if (!res.ok) {
      const err = new Error(data.detail || res.statusText || "请求失败");
      err.status = res.status;
      err.payload = data;
      throw err;
    }
    return data;
  }

  window.CobsquayApi = {
    readToken,
    writeSession,
    clearSession,
    login(username, password) {
      return request("/api/auth/login", { method: "POST", body: { username, password } });
    },
    me() {
      return request("/api/auth/me");
    },
    health() {
      return request("/api/meta/health");
    },
    berths() {
      return request("/api/hoist/berths");
    },
    feeds() {
      return request("/api/hoist/feeds");
    },
    feed(payload) {
      return request("/api/hoist/feed", { method: "POST", body: payload });
    },
    sandbox(body) {
      return request("/api/hoist/sandbox", { method: "POST", body: body });
    },
    cursor() {
      return request("/api/hoist/cursor");
    },
    cursorReset() {
      return request("/api/hoist/cursor/reset", { method: "POST", body: {} });
    },
    formalCommit(body) {
      return request("/api/hoist/formal", { method: "POST", body: body });
    },
    formalList(berthId) {
      const q = berthId ? "?berth_id=" + berthId : "";
      return request("/api/hoist/formal" + q);
    },
    refuseList() {
      return request("/api/refuse/list");
    },
    refuseProbe(body) {
      return request("/api/refuse/probe", { method: "POST", body: body });
    },
    lineBoard(berthId) {
      const q = berthId ? "?berth_id=" + berthId : "";
      return request("/api/lineperf/board" + q);
    },
    lineSample(body) {
      return request("/api/lineperf/sample", { method: "POST", body: body });
    },
    cuts() {
      return request("/api/cuts/");
    },
    cutProbe(id, body) {
      return request("/api/cuts/" + id + "/probe", { method: "POST", body: body || {} });
    },
  };
})();