<template>
  <div class="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
    <!-- Header -->
    <div class="flex items-center justify-between px-4 py-3 border-b border-gray-100 bg-gray-50">
      <div class="flex items-center gap-2">
        <span class="text-lg">📈</span>
        <h2 class="text-sm font-semibold text-gray-800">NGX Live Prices</h2>
        <span
          v-if="lastUpdated"
          class="text-xs text-gray-400"
        >
          · updated {{ timeAgo }}
        </span>
      </div>
      <button
        class="text-xs px-3 py-1 rounded-lg bg-blue-100 hover:bg-blue-200 text-blue-700 font-medium transition-colors disabled:opacity-50"
        :disabled="isLoading"
        @click="$emit('refresh')"
      >
        {{ isLoading ? "Loading…" : "Refresh" }}
      </button>
    </div>

    <!-- Error state -->
    <div
      v-if="error"
      class="px-4 py-3 text-sm text-red-600 bg-red-50 border-b border-red-100"
    >
      ⚠️ {{ error }}
    </div>

    <!-- Loading skeleton -->
    <div v-if="isLoading && stocks.length === 0" class="divide-y divide-gray-50">
      <div
        v-for="n in 8"
        :key="n"
        class="flex items-center justify-between px-4 py-3 animate-pulse"
      >
        <div class="space-y-1">
          <div class="h-3 w-20 bg-gray-200 rounded" />
          <div class="h-2.5 w-32 bg-gray-100 rounded" />
        </div>
        <div class="h-4 w-24 bg-gray-200 rounded" />
      </div>
    </div>

    <!-- Stock list -->
    <div v-else class="divide-y divide-gray-50 max-h-[520px] overflow-y-auto">
      <div
        v-for="stock in stocks"
        :key="stock.symbol"
        class="flex items-center justify-between px-4 py-3 hover:bg-gray-50 transition-colors cursor-default"
      >
        <div>
          <p class="text-sm font-semibold text-gray-900">{{ stock.symbol }}</p>
          <p class="text-xs text-gray-500 truncate max-w-[140px]">{{ stock.name }}</p>
        </div>
        <div class="text-right">
          <p
            v-if="stock.price !== null"
            class="text-sm font-bold text-gray-900"
          >
            {{ formatPrice(stock.price) }}
          </p>
          <p v-else class="text-sm text-gray-400 italic">
            {{ stock.error ? "Error" : "N/A" }}
          </p>
          <p class="text-xs text-gray-400">NGN</p>
        </div>
      </div>

      <div v-if="!isLoading && stocks.length === 0" class="px-4 py-8 text-center text-gray-400 text-sm">
        No stock data. Click Refresh to load.
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { StockPrice } from "~/types";

const props = defineProps<{
  stocks: StockPrice[];
  isLoading: boolean;
  error: string | null;
  lastUpdated: Date | null;
}>();

defineEmits<{ refresh: [] }>();

const { formatPrice } = useStocks();

const timeAgo = computed(() => {
  if (!props.lastUpdated) return "";
  const diff = Math.floor((Date.now() - props.lastUpdated.getTime()) / 1000);
  if (diff < 60) return `${diff}s ago`;
  return `${Math.floor(diff / 60)}m ago`;
});
</script>
