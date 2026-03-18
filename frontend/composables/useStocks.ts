import type { StockPrice } from "~/types";

export const useStocks = () => {
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase as string;

  const stocks = ref<StockPrice[]>([]);
  const isLoading = ref(false);
  const error = ref<string | null>(null);
  const lastUpdated = ref<Date | null>(null);

  const fetchStocks = async () => {
    isLoading.value = true;
    error.value = null;

    try {
      const data = await $fetch<StockPrice[]>(`${apiBase}/api/stocks`);
      stocks.value = data;
      lastUpdated.value = new Date();
    } catch (err: unknown) {
      error.value =
        err instanceof Error ? err.message : "Failed to load stock prices.";
    } finally {
      isLoading.value = false;
    }
  };

  const fetchSingleStock = async (symbol: string): Promise<StockPrice | null> => {
    try {
      return await $fetch<StockPrice>(`${apiBase}/api/stocks/${symbol}`);
    } catch {
      return null;
    }
  };

  // Format price in NGN
  const formatPrice = (price: number | null): string => {
    if (price === null) return "N/A";
    return new Intl.NumberFormat("en-NG", {
      style: "currency",
      currency: "NGN",
      minimumFractionDigits: 2,
    }).format(price);
  };

  return {
    stocks: readonly(stocks),
    isLoading: readonly(isLoading),
    error: readonly(error),
    lastUpdated: readonly(lastUpdated),
    fetchStocks,
    fetchSingleStock,
    formatPrice,
  };
};
