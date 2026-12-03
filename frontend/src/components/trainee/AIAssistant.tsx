"use client";

import { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Button, Input } from "@/components/ui";
import { ChatBubbleLeftRightIcon, PaperAirplaneIcon, ArrowRightIcon } from "@heroicons/react/24/outline";
import { ROUTES } from "@/lib/constants";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
}

interface AIAssistantProps {
  onSendMessage?: (message: string) => Promise<string>;
  isSessionActive?: boolean;
}

export function AIAssistant({ onSendMessage, isSessionActive = false }: AIAssistantProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "welcome",
      role: "assistant",
      content: "Hello! I'm your AI learning assistant. How can I help you today?",
    },
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: "user",
      content: input.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      let response: string;
      if (onSendMessage) {
        response = await onSendMessage(userMessage.content);
      } else {
        await new Promise((resolve) => setTimeout(resolve, 1000));
        response = getPlaceholderResponse(userMessage.content);
      }

      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        role: "assistant",
        content: response,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `error-${Date.now()}`,
          role: "assistant",
          content: "Sorry, I encountered an error. Please try again.",
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <Card className="flex flex-col">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <ChatBubbleLeftRightIcon className="h-5 w-5" />
          AI Learning Assistant
        </CardTitle>
        <Link href={ROUTES.CHAT}>
          <Button variant="ghost" size="sm">
            Full Chat
            <ArrowRightIcon className="ml-1 h-4 w-4" />
          </Button>
        </Link>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col">
        <div className="flex-1 overflow-y-auto max-h-64 space-y-3 mb-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[80%] rounded-lg px-3 py-2 text-sm ${
                  message.role === "user"
                    ? "bg-primary-600 text-white"
                    : "bg-secondary-100 text-secondary-900"
                }`}
              >
                {message.content}
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-secondary-100 rounded-lg px-3 py-2">
                <div className="flex gap-1">
                  <span className="w-2 h-2 bg-secondary-400 rounded-full animate-bounce" />
                  <span className="w-2 h-2 bg-secondary-400 rounded-full animate-bounce delay-100" />
                  <span className="w-2 h-2 bg-secondary-400 rounded-full animate-bounce delay-200" />
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="flex gap-2">
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask me anything about your courses..."
            disabled={isLoading}
            className="flex-1"
          />
          <Button
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            size="md"
          >
            <PaperAirplaneIcon className="h-4 w-4" />
          </Button>
        </div>

        {!isSessionActive && (
          <p className="mt-2 text-xs text-secondary-400 text-center">
            This is a quick chat preview. Open full chat for complete conversation history.
          </p>
        )}
      </CardContent>
    </Card>
  );
}

function getPlaceholderResponse(question: string): string {
  const lowerQuestion = question.toLowerCase();

  if (lowerQuestion.includes("help") || lowerQuestion.includes("how")) {
    return "I'd be happy to help! You can ask me about your courses, assignments, or any learning topics. For more detailed assistance, try the full chat feature.";
  }

  if (lowerQuestion.includes("course") || lowerQuestion.includes("learn")) {
    return "Great question about learning! Check out the 'My Courses' section to see your enrolled paths, or browse new courses in 'Recommended Learning'.";
  }

  if (lowerQuestion.includes("assignment") || lowerQuestion.includes("quiz")) {
    return "You can find all your pending assignments and quizzes in the 'Assignments & Quizzes' section above. Need help with a specific one?";
  }

  return "That's an interesting question! I'm here to help with your learning journey. Feel free to ask about courses, assignments, or any topic you're studying.";
}
