<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Navbar -->
    <header class="bg-white border-b border-gray-100 sticky top-0 z-10 shadow-sm">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 h-14 flex items-center justify-between">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-lg bg-green-600 flex items-center justify-center">
            <span class="text-white font-bold text-sm">N</span>
          </div>
          <span class="font-bold text-gray-900">NGX Stock Agent</span>
          <span class="hidden sm:inline text-xs px-2 py-0.5 rounded-full bg-green-100 text-green-700 font-medium">
            AI-Powered
          </span>
        </div>
        <div class="flex items-center gap-2 text-xs text-gray-500">
          <span
            :class="[
              'w-2 h-2 rounded-full',
              apiOnline ? 'bg-green-500' : 'bg-red-400',
            ]"
          />
          {{ apiOnline ? "API Online" : "API Offline" }}
        </div>
      </div>
    </header>

    <!-- Main layout -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 py-6">
      <div class="flex flex-col lg:flex-row gap-6 h-[calc(100vh-6.5rem)]">

        <!-- Chat panel -->
        <div class="flex-1 bg-white rounded-2xl shadow-sm border border-gray-100 flex flex-col overflow-hidden min-h-[500px]">
          <ChatInterface
            :messages="messages"
            :is-loading="isLoading"
            :pending-interrupt="pendingInterrupt"
            @send="sendMessage"
            @reset="resetConversation"
          />
        </div>

        <!-- Sidebar: stock ticker -->
        <div class="lg:w-72 xl:w-80 flex-shrink-0">
          <StockTicker
            :stocks="stocks"
            :is-loading="stocksLoading"
            :error="stocksError"
            :last-updated="lastUpdated"
            @refresh="fetchStocks"
          />
        </div>
      </div>
    </main>

    <!-- HITL Approval Modal -->
    <ApprovalModal
      :show="!!pendingInterrupt"
      :interrupt="pendingInterrupt"
      @approve="approve"
    />
  </div>
</template>

<script setup lang="ts">
const config = useRuntimeConfig();
const apiBase = config.public.apiBase as string;

// Chat
const { messages, isLoading, pendingInterrupt, sendMessage, approve, resetConversation } = useChat();

// Stocks
const { stocks, isLoading: stocksLoading, error: stocksError, lastUpdated, fetchStocks } = useStocks();

// API health check
const apiOnline = ref(false);
const checkApi = async () => {
  try {
    await $fetch(`${apiBase}/`);
    apiOnline.value = true;
  } catch {
    apiOnline.value = false;
  }
};

onMounted(async () => {
  await Promise.all([checkApi(), fetchStocks()]);

  // Auto-refresh stock prices every 60 seconds
  useIntervalFn(fetchStocks, 60_000);
});
</script>
