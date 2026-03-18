<template>
  <div class="flex flex-col h-full">
    <!-- Messages -->
    <div
      ref="messagesEl"
      class="flex-1 overflow-y-auto px-4 py-4 space-y-4"
    >
      <!-- Welcome state -->
      <div
        v-if="messages.length === 0"
        class="flex flex-col items-center justify-center h-full gap-4 text-center py-12"
      >
        <div class="w-16 h-16 rounded-2xl bg-green-100 flex items-center justify-center">
          <span class="text-3xl">🇳🇬</span>
        </div>
        <div>
          <h3 class="text-lg font-semibold text-gray-800">NGX Stock Agent</h3>
          <p class="text-sm text-gray-500 mt-1 max-w-xs">
            Ask about Nigerian stocks — get live prices, analyse companies, or place buy orders with approval.
          </p>
        </div>
        <div class="grid grid-cols-1 gap-2 w-full max-w-sm">
          <button
            v-for="suggestion in suggestions"
            :key="suggestion"
            class="text-left text-sm px-4 py-2.5 rounded-xl border border-gray-200 hover:border-green-400 hover:bg-green-50 text-gray-700 transition-colors"
            @click="$emit('send', suggestion)"
          >
            {{ suggestion }}
          </button>
        </div>
      </div>

      <!-- Message list -->
      <template v-else>
        <div
          v-for="msg in messages"
          :key="msg.id"
          :class="[
            'flex gap-3',
            msg.role === 'user' ? 'flex-row-reverse' : 'flex-row',
          ]"
        >
          <!-- Avatar -->
          <div
            :class="[
              'w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center text-sm',
              msg.role === 'user'
                ? 'bg-green-600 text-white'
                : msg.role === 'system'
                ? 'bg-red-100 text-red-600'
                : 'bg-gray-100 text-gray-600',
            ]"
          >
            {{ msg.role === 'user' ? '👤' : msg.role === 'system' ? '⚙️' : '🤖' }}
          </div>

          <!-- Bubble -->
          <div
            :class="[
              'max-w-[75%] px-4 py-3 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap',
              msg.role === 'user'
                ? 'bg-green-600 text-white rounded-tr-sm'
                : msg.role === 'system'
                ? 'bg-red-50 text-red-700 border border-red-100 rounded-tl-sm'
                : 'bg-white border border-gray-100 text-gray-800 shadow-sm rounded-tl-sm',
            ]"
          >
            {{ msg.content }}
            <span class="block text-right text-xs opacity-50 mt-1">
              {{ formatTime(msg.timestamp) }}
            </span>
          </div>
        </div>

        <!-- Typing indicator -->
        <div v-if="isLoading" class="flex gap-3">
          <div class="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center text-sm">🤖</div>
          <div class="bg-white border border-gray-100 shadow-sm rounded-2xl rounded-tl-sm px-4 py-3">
            <div class="flex gap-1 items-center">
              <span
                v-for="i in 3"
                :key="i"
                class="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce"
                :style="{ animationDelay: `${(i - 1) * 0.15}s` }"
              />
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Input bar -->
    <div class="border-t border-gray-100 px-4 py-3 bg-white">
      <form class="flex gap-2" @submit.prevent="handleSend">
        <input
          v-model="inputText"
          type="text"
          placeholder="Ask about NGX stocks…"
          :disabled="isLoading || !!pendingInterrupt"
          class="flex-1 px-4 py-2.5 rounded-xl border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-green-400 focus:border-transparent disabled:opacity-50 disabled:bg-gray-50"
        />
        <button
          type="submit"
          :disabled="!inputText.trim() || isLoading || !!pendingInterrupt"
          class="px-4 py-2.5 rounded-xl bg-green-600 hover:bg-green-700 text-white font-medium text-sm transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
        >
          Send
        </button>
        <button
          v-if="messages.length > 0"
          type="button"
          title="New conversation"
          class="px-3 py-2.5 rounded-xl border border-gray-200 hover:bg-gray-50 text-gray-500 text-sm transition-colors"
          @click="$emit('reset')"
        >
          🔄
        </button>
      </form>
      <p v-if="pendingInterrupt" class="text-xs text-amber-600 mt-2">
        ⏸️ Waiting for your approval above before continuing…
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ChatMessage, InterruptResponse } from "~/types";

const props = defineProps<{
  messages: ChatMessage[];
  isLoading: boolean;
  pendingInterrupt: InterruptResponse | null;
}>();

const emit = defineEmits<{
  send: [message: string];
  reset: [];
}>();

const inputText = ref("");
const messagesEl = ref<HTMLElement | null>(null);

const suggestions = [
  "What are the top NGX stocks by price?",
  "Show me the current price of DANGCEM",
  "What is the price of GTCO and ZENITHBANK?",
  "Buy 5 shares of MTNN at current price",
];

const handleSend = () => {
  const msg = inputText.value.trim();
  if (!msg) return;
  emit("send", msg);
  inputText.value = "";
};

const formatTime = (date: Date) =>
  date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

// Auto-scroll to bottom on new messages
watch(
  () => props.messages.length,
  async () => {
    await nextTick();
    if (messagesEl.value) {
      messagesEl.value.scrollTop = messagesEl.value.scrollHeight;
    }
  }
);
</script>
