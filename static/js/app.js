/* global Vue, CobsquayApi, CobsquayViews */
const { createApp } = Vue;

createApp({
  data() {
    return {
      route: "login",
      toast: "",
      session: {
        token: CobsquayApi.readToken(),
        displayName: window.localStorage.getItem("cobsquay_display") || "",
      },
      navItems: [
        { id: "feed", label: "吊次遥测投喂" },
        { id: "sandbox", label: "填充帧沙箱" },
        { id: "formal", label: "正式吊次册" },
        { id: "refuse", label: "拒帧廊" },
        { id: "lineperf", label: "线速稳定板" },
      ],
      api: CobsquayApi,
    };
  },
  computed: {
    activeView() {
      if (!this.session.token && this.route !== "login") {
        return CobsquayViews.LoginView;
      }
      const map = {
        login: CobsquayViews.LoginView,
        feed: CobsquayViews.FeedView,
        sandbox: CobsquayViews.SandboxView,
        formal: CobsquayViews.FormalView,
        refuse: CobsquayViews.RefuseView,
        lineperf: CobsquayViews.LinePerfView,
      };
      return map[this.route] || CobsquayViews.FeedView;
    },
  },
  mounted() {
    if (this.session.token) {
      this.route = "feed";
      this.api
        .me()
        .then((u) => {
          this.session.displayName = u.display_name || u.username;
        })
        .catch(() => this.logout());
    }
    this.api.health().catch(() => {});
  },
  methods: {
    navigate(id) {
      this.route = id;
    },
    onLogin(payload) {
      this.session.token = payload.token;
      this.session.displayName = payload.display_name || payload.username;
      CobsquayApi.writeSession(payload.token, this.session.displayName);
      this.route = "feed";
      this.showToast("登录成功");
    },
    logout() {
      CobsquayApi.clearSession();
      this.session.token = "";
      this.session.displayName = "";
      this.route = "login";
    },
    showToast(msg) {
      this.toast = msg;
      window.setTimeout(() => {
        this.toast = "";
      }, 2800);
    },
  },
}).mount("#app");