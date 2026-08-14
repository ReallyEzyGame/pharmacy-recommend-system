import { getAuth } from '@firebase/auth';
import { create } from 'zustand';

export interface Message {
  id: string;
  sender: 'ai' | 'user';
  text: string;
  retrieved_context?: string[];
  safety_warning?: string;
}

interface ChatState {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  sendMessage: (text: string, currentMedications: string[]) => Promise<void>;
  clearMessages: () => void;
}

const INITIAL_MESSAGES: Message[] = [
  {
    id: '1',
    sender: 'ai',
    text: 'Hello. I am your medical recommendation assistant. How can I help you today? You can describe your symptoms or ask me about specific medications.'
  }
];

const useChatStore = create<ChatState>((set, get) => ({
    messages: INITIAL_MESSAGES,
    isLoading: false,
    error: null,
    sendMessage: async (text: string, currentMedications: string[]) => {
        if (!text.trim()) return;

        const userMessage: Message = {
            id: Date.now().toString(),
            sender: 'user',
            text: text
        };

        set({ messages: [...get().messages, userMessage], isLoading: true, error: null });

        try {
            const auth = getAuth();
            const user = auth.currentUser;
            const token = user ? await user.getIdToken() : null;

            const headers: Record<string, string> = {
                'Content-Type': 'application/json'
            };

            if (token) {
                headers['Authorization'] = `Bearer ${token}`;
            }

            const response = await fetch("/api/chat", {
                method: "POST",
                headers: headers,
                body: JSON.stringify({ 
                    message: text, 
                    current_medications: currentMedications
                })
            });

            if (!response.ok) {
                throw new Error(`Server responded with status ${response.status}`);
            }
            const data = await response.json();
            
            const aiMessage: Message = {
                id: (Date.now() + 1).toString(),
                sender: 'ai',
                text: data.reply,
                retrieved_context: data.retrieved_context,
                safety_warning: data.safety_warning
            };
            
            set({ messages: [...get().messages, aiMessage], isLoading: false });
        } catch (error: any) {
            console.error("Error sending message:", error);
            set({ isLoading: false, error: error.message });
            
            const errorMessage: Message = {
                id: (Date.now() + 1).toString(),
                sender: 'ai',
                text: "Sorry, I encountered an error while processing your request."
            };
            set({ messages: [...get().messages, errorMessage] });
        }
    },
    clearMessages: () => set({ messages: INITIAL_MESSAGES, error: null, isLoading: false })
}));

export default useChatStore;
