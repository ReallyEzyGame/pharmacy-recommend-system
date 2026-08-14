import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Paperclip, Mic, AlertTriangle } from 'lucide-react';
import './HealthChat.css';
import useChatStore from './store/UseChat';
import useStore from './store/UseMedSearch';

export default function HealthChat() {
  const { messages, isLoading: isTyping, sendMessage } = useChatStore();
  const { currentMedications } = useStore();
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isTyping) return;

    const currentInput = input;
    setInput('');
    await sendMessage(currentInput, currentMedications.map(m => m.med_name));
  };

  return (
    <div className="chat-container animate-fade-in">
      <div className="chat-header">
        <div className="ai-avatar">
          <Bot size={24} />
        </div>
        <div className="ai-info">
          <h3>Health Assistant AI</h3>
          <p>
            <span className="status-dot"></span> Online and ready to help
          </p>
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((msg) => (
          <div key={msg.id} className={`message-wrapper ${msg.sender}`}>
            <div className="message-avatar">
              {msg.sender === 'ai' ? <Bot size={20} /> : <User size={20} />}
            </div>
            <div className="message-bubble">
              {msg.text}
              {msg.safety_warning && (
                <div className="safety-warning">
                  <AlertTriangle size={16} />
                  <span>{msg.safety_warning}</span>
                </div>
              )}
            </div>
          </div>
        ))}
        {isTyping && (
          <div className="message-wrapper ai">
            <div className="message-avatar">
              <Bot size={20} />
            </div>
            <div className="message-bubble typing-indicator">
              Typing...
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-area">
        <form className="chat-form" onSubmit={handleSend}>
          <button type="button" className="btn-icon action-btn">
            <Paperclip size={20} />
          </button>
          
          <input
            type="text"
            className="chat-input"
            placeholder="Type your message here..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          
          <div className="chat-actions">
            <button type="button" className="btn-icon action-btn">
              <Mic size={20} />
            </button>
            <button 
              type="submit" 
              className="send-btn"
              disabled={!input.trim() || isTyping}
            >
              <Send size={18} />
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
