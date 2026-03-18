// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: "2024-11-01",
  devtools: { enabled: true },
  modules: ["@nuxtjs/tailwindcss", "@vueuse/nuxt"],
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000",
    },
  },
  app: {
    head: {
      title: "NGX Stock Agent",
      meta: [
        {
          name: "description",
          content:
            "AI-powered Nigerian Stock Exchange trading assistant with human-in-the-loop approval",
        },
      ],
    },
  },
});
