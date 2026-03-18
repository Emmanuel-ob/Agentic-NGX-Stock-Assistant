<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="show"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm"
      >
        <div
          class="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 space-y-6 border border-gray-100"
        >
          <!-- Header -->
          <div class="flex items-center gap-3">
            <div
              class="w-10 h-10 rounded-full bg-amber-100 flex items-center justify-center flex-shrink-0"
            >
              <span class="text-xl">⚠️</span>
            </div>
            <div>
              <h2 class="text-lg font-semibold text-gray-900">Order Approval</h2>
              <p class="text-sm text-gray-500">Human-in-the-loop confirmation required</p>
            </div>
          </div>

          <!-- Question -->
          <p class="text-gray-700 text-sm leading-relaxed bg-gray-50 rounded-xl p-4 border border-gray-200">
            {{ question }}
          </p>

          <!-- Meta breakdown -->
          <div v-if="hasMeta" class="grid grid-cols-2 gap-3 text-sm">
            <div v-if="meta.symbol" class="bg-blue-50 rounded-lg p-3">
              <p class="text-blue-600 font-medium text-xs uppercase tracking-wide">Ticker</p>
              <p class="text-blue-900 font-bold text-base mt-1">{{ meta.symbol }}</p>
            </div>
            <div v-if="meta.quantity" class="bg-purple-50 rounded-lg p-3">
              <p class="text-purple-600 font-medium text-xs uppercase tracking-wide">Quantity</p>
              <p class="text-purple-900 font-bold text-base mt-1">{{ meta.quantity }} shares</p>
            </div>
            <div v-if="meta.price_per_share" class="bg-green-50 rounded-lg p-3">
              <p class="text-green-600 font-medium text-xs uppercase tracking-wide">Price / Share</p>
              <p class="text-green-900 font-bold text-base mt-1">{{ formatNGN(meta.price_per_share) }}</p>
            </div>
            <div v-if="meta.total" class="bg-orange-50 rounded-lg p-3">
              <p class="text-orange-600 font-medium text-xs uppercase tracking-wide">Total Cost</p>
              <p class="text-orange-900 font-bold text-base mt-1">{{ formatNGN(meta.total) }}</p>
            </div>
          </div>

          <!-- Actions -->
          <div class="flex gap-3">
            <button
              class="flex-1 px-4 py-3 rounded-xl bg-green-600 hover:bg-green-700 text-white font-semibold transition-colors"
              @click="$emit('approve', 'yes')"
            >
              ✅ Approve
            </button>
            <button
              class="flex-1 px-4 py-3 rounded-xl bg-red-100 hover:bg-red-200 text-red-700 font-semibold transition-colors"
              @click="$emit('approve', 'no')"
            >
              ❌ Decline
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import type { InterruptResponse } from "~/types";

const props = defineProps<{
  show: boolean;
  interrupt: InterruptResponse | null;
}>();

defineEmits<{
  approve: [decision: "yes" | "no"];
}>();

const question = computed(() => props.interrupt?.question ?? "");
const meta = computed(() => props.interrupt?.meta ?? {});
const hasMeta = computed(() => Object.keys(meta.value).length > 0);

const formatNGN = (value: number) =>
  new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    minimumFractionDigits: 2,
  }).format(value);
</script>

<style scoped>
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
