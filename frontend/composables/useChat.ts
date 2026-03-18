import type { AgentResponse, ChatMessage, InterruptResponse } from "~/types";

export const useChat = () => {
  const config = useRuntimeConfig();
  const apiBase = config.public.apiBase as string;

  const messages = ref<ChatMessage[]>([]);
  const threadId = ref<string | null>(null);
  const isLoading = ref(false);
  const pendingInterrupt = ref<InterruptResponse | null>(null);
  const error = ref<string | null>(null);

  const addMessage = (role: ChatMessage["role"], content: string) => {
    messages.value.push({
      id: crypto.randomUUID(),
      role,
      content,
      timestamp: new Date(),
    });
  };

  const sendMessage = async (userMessage: string) => {
    if (!userMessage.trim()) return;
    error.value = null;
    addMessage("user", userMessage);
    isLoading.value = true;

    try {
      const response = await $fetch<AgentResponse>(`${apiBase}/api/chat`, {
        method: "POST",
        body: {
          message: userMessage,
          thread_id: threadId.value ?? undefined,
        },
      });

      // Always persist thread_id from the response
      threadId.value = response.thread_id;

      if (response.type === "interrupt") {
        pendingInterrupt.value = response;
        addMessage(
          "assistant",
          `⏸️ **Approval required**\n\n${response.question}`
        );
      } else {
        addMessage("assistant", response.content);
      }
    } catch (err: unknown) {
      const msg =
        err instanceof Error ? err.message : "Failed to reach the agent API.";
      error.value = msg;
      addMessage("system", `❌ Error: ${msg}`);
    } finally {
      isLoading.value = false;
    }
  };

  const approve = async (decision: "yes" | "no") => {
    if (!threadId.value || !pendingInterrupt.value) return;
    error.value = null;
    isLoading.value = true;
    pendingInterrupt.value = null;

    try {
      const response = await $fetch<AgentResponse>(`${apiBase}/api/approve`, {
        method: "POST",
        body: { thread_id: threadId.value, decision },
      });

      if (response.type === "interrupt") {
        pendingInterrupt.value = response;
        addMessage(
          "assistant",
          `⏸️ **Approval required**\n\n${response.question}`
        );
      } else {
        addMessage("assistant", response.content);
      }
    } catch (err: unknown) {
      const msg =
        err instanceof Error ? err.message : "Failed to submit decision.";
      error.value = msg;
      addMessage("system", `❌ Error: ${msg}`);
    } finally {
      isLoading.value = false;
    }
  };

  const resetConversation = () => {
    messages.value = [];
    threadId.value = null;
    pendingInterrupt.value = null;
    error.value = null;
  };

  return {
    messages: readonly(messages),
    threadId: readonly(threadId),
    isLoading: readonly(isLoading),
    pendingInterrupt: readonly(pendingInterrupt),
    error: readonly(error),
    sendMessage,
    approve,
    resetConversation,
  };
};
