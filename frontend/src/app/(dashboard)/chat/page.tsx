"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { useAuthStore } from "@/stores";
import { chatService } from "@/services/learningService";
import { ChatSidebar, ChatMessage, ChatInput, SourceDocuments } from "@/components/chat";
import { Skeleton } from "@/components/ui";
import { ChatBubbleLeftRightIcon, ExclamationCircleIcon } from "@heroicons/react/24/outline";
import type { ChatSession, ChatSessionDetail, ChatMessage as ChatMessageType } from "@/types/learning";

export default function ChatPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [currentSession, setCurrentSession] = useState<ChatSessionDetail | null>(null);
  const [isLoadingSessions, setIsLoadingSessions] = useState(true);
  const [isLoadingSession, setIsLoadingSession] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastSourceDocs, setLastSourceDocs] = useState<string[] | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [currentSession?.messages, scrollToBottom]);

  const loadSessions = useCallback(async () => {
    if (!user?.id || !tenantId) return;

    try {
      setIsLoadingSessions(true);
      const data = await chatService.getSessions(user.id, tenantId);
      setSessions(data);
    } catch (err) {
      console.error("Failed to load sessions:", err);
      setError("Failed to load chat sessions");
    } finally {
      setIsLoadingSessions(false);
    }
  }, [user?.id, tenantId]);

  useEffect(() => {
    loadSessions();
  }, [loadSessions]);

  const loadSession = useCallback(async (sessionId: number) => {
    try {
      setIsLoadingSession(true);
      setError(null);
      setLastSourceDocs(null);
      const data = await chatService.getSession(sessionId);
      setCurrentSession(data);
    } catch (err) {
      console.error("Failed to load session:", err);
      setError("Failed to load chat session");
    } finally {
      setIsLoadingSession(false);
    }
  }, []);

  const handleSelectSession = useCallback((sessionId: number) => {
    loadSession(sessionId);
  }, [loadSession]);

  const handleNewSession = useCallback(async () => {
    if (!user?.id || !tenantId) return;

    try {
      setError(null);
      const newSession = await chatService.createSession(
        tenantId,
        user.id,
        "New Chat"
      );
      setSessions((prev) => [
        { ...newSession, total_messages: 0 } as ChatSession,
        ...prev,
      ]);
      setCurrentSession({ ...newSession, messages: [] } as ChatSessionDetail);
      setLastSourceDocs(null);
    } catch (err) {
      console.error("Failed to create session:", err);
      setError("Failed to create new chat session");
    }
  }, [user?.id, tenantId]);

  const handleDeleteSession = useCallback(async (sessionId: number) => {
    if (!tenantId) return;

    try {
      await chatService.closeSession(sessionId, tenantId);
      setSessions((prev) => prev.filter((s) => s.id !== sessionId));
      if (currentSession?.id === sessionId) {
        setCurrentSession(null);
        setLastSourceDocs(null);
      }
    } catch (err) {
      console.error("Failed to delete session:", err);
      setError("Failed to delete chat session");
    }
  }, [tenantId, currentSession?.id]);

  const handleSendMessage = useCallback(async (message: string, useRag?: boolean) => {
    if (!currentSession || !tenantId) return;

    const userMessage: ChatMessageType = {
      id: Date.now(),
      session_id: currentSession.id,
      role: "user",
      content: message,
      created_at: new Date().toISOString(),
    };

    setCurrentSession((prev) => {
      if (!prev) return prev;
      return { ...prev, messages: [...prev.messages, userMessage] };
    });

    setIsSending(true);
    setError(null);

    try {
      const response = await chatService.sendMessage(
        currentSession.id,
        tenantId,
        { message, use_rag: useRag, temperature: 0.7 }
      );

      const assistantMessage: ChatMessageType = {
        id: Date.now() + 1,
        session_id: currentSession.id,
        role: "assistant",
        content: response.assistant_message,
        created_at: new Date().toISOString(),
      };

      setCurrentSession((prev) => {
        if (!prev) return prev;
        return { ...prev, messages: [...prev.messages, assistantMessage] };
      });

      if (response.source_documents && response.source_documents.length > 0) {
        setLastSourceDocs(response.source_documents);
      } else {
        setLastSourceDocs(null);
      }

      setSessions((prev) =>
        prev.map((s) =>
          s.id === currentSession.id
            ? { ...s, total_messages: s.total_messages + 2 }
            : s
        )
      );
    } catch (err) {
      console.error("Failed to send message:", err);
      setError("Failed to send message. Please try again.");
      setCurrentSession((prev) => {
        if (!prev) return prev;
        return { ...prev, messages: prev.messages.slice(0, -1) };
      });
    } finally {
      setIsSending(false);
    }
  }, [currentSession, tenantId]);

  if (!user || !tenantId) {
    return (
      <div className="flex h-full items-center justify-center">
        <p className="text-secondary-500">Please log in to access AI Chat</p>
      </div>
    );
  }

  return (
    <div className="flex h-[calc(100vh-4rem)] bg-white">
      <ChatSidebar
        sessions={sessions}
        currentSessionId={currentSession?.id ?? null}
        isLoading={isLoadingSessions}
        onSelectSession={handleSelectSession}
        onNewSession={handleNewSession}
        onDeleteSession={handleDeleteSession}
      />

      <div className="flex flex-1 flex-col">
        {error && (
          <div className="flex items-center gap-2 border-b border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">
            <ExclamationCircleIcon className="h-5 w-5" />
            {error}
          </div>
        )}

        {!currentSession ? (
          <div className="flex flex-1 flex-col items-center justify-center text-center">
            <ChatBubbleLeftRightIcon className="mb-4 h-16 w-16 text-secondary-300" />
            <h2 className="text-xl font-semibold text-secondary-900">
              Welcome to AI Chat
            </h2>
            <p className="mt-2 max-w-md text-secondary-500">
              Get instant answers to your questions about training materials,
              company policies, and more. Start a new conversation or select an
              existing one from the sidebar.
            </p>
            <button
              onClick={handleNewSession}
              className="mt-6 rounded-lg bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700 transition-colors"
            >
              Start New Chat
            </button>
          </div>
        ) : isLoadingSession ? (
          <div className="flex-1 p-4">
            <div className="space-y-4">
              {[...Array(3)].map((_, i) => (
                <div key={i} className={`flex ${i % 2 === 0 ? "justify-end" : "justify-start"}`}>
                  <Skeleton className="h-20 w-3/4 rounded-2xl" />
                </div>
              ))}
            </div>
          </div>
        ) : (
          <>
            <div className="flex-1 overflow-y-auto">
              {currentSession.messages.length === 0 ? (
                <div className="flex h-full flex-col items-center justify-center text-center px-4">
                  <ChatBubbleLeftRightIcon className="mb-4 h-12 w-12 text-secondary-300" />
                  <p className="text-secondary-500">
                    No messages yet. Start the conversation!
                  </p>
                  <p className="mt-2 text-sm text-secondary-400">
                    You can ask questions about your training materials, company
                    policies, or get help with your learning journey.
                  </p>
                </div>
              ) : (
                <div className="py-4">
                  {currentSession.messages.map((msg) => (
                    <ChatMessage
                      key={msg.id}
                      message={msg}
                      userName={user.full_name || user.username}
                    />
                  ))}
                  {lastSourceDocs && lastSourceDocs.length > 0 && (
                    <div className="px-4 pb-4">
                      <SourceDocuments sources={lastSourceDocs} />
                    </div>
                  )}
                  {isSending && (
                    <div className="flex gap-3 px-4 py-3">
                      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-secondary-100">
                        <span className="text-xs font-medium text-secondary-700">AI</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <div className="h-2 w-2 animate-bounce rounded-full bg-secondary-400" style={{ animationDelay: "0ms" }} />
                        <div className="h-2 w-2 animate-bounce rounded-full bg-secondary-400" style={{ animationDelay: "150ms" }} />
                        <div className="h-2 w-2 animate-bounce rounded-full bg-secondary-400" style={{ animationDelay: "300ms" }} />
                      </div>
                    </div>
                  )}
                  <div ref={messagesEndRef} />
                </div>
              )}
            </div>

            <ChatInput
              onSend={handleSendMessage}
              disabled={isSending}
              placeholder={
                isSending ? "Waiting for response..." : "Ask me anything..."
              }
            />
          </>
        )}
      </div>
    </div>
  );
}
