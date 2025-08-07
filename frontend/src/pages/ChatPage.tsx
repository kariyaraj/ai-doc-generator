import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Send, 
  Download, 
  FileText, 
  MessageSquare, 
  Sparkles,
  User,
  Bot,
  CheckCircle,
  AlertCircle
} from 'lucide-react';
import toast from 'react-hot-toast';

import { ChatMessage, TemplateMeta } from '../types';
import { apiClient } from '../api';

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [templates, setTemplates] = useState<TemplateMeta[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateMeta | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isComplete, setIsComplete] = useState(false);
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);
  const [initializing, setInitializing] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadTemplates();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Debug useEffect to monitor sessionId changes
  useEffect(() => {
    console.log('SessionId state changed:', sessionId);
  }, [sessionId]);

  const loadTemplates = async () => {
    try {
      console.log('Loading templates...');
      const data = await apiClient.fetchTemplates();
      console.log('Templates loaded:', data);
      setTemplates(data);
      
      // Auto-select the first template (Services Agreement) and start chat
      if (data.length > 0) {
        await handleTemplateSelect(data[0]);
      }
    } catch (error) {
      console.error('Error loading templates:', error);
      toast.error('Failed to load templates');
    } finally {
      setInitializing(false);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async () => {
    if (!input.trim() || loading) {
      console.log('Cannot send message:', { 
        hasInput: !!input.trim(), 
        hasSessionId: !!sessionId, 
        sessionId: sessionId,
        loading 
      });
      return;
    }

    console.log('Sending message:', input.trim(), 'Session ID:', sessionId);

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      sender: 'user',
      text: input.trim(),
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      // If no session exists, start one first
      let currentSessionId = sessionId;
      if (!currentSessionId) {
        console.log('No session exists, starting new session...');
        const session = await apiClient.startChatSession('services_agreement');
        currentSessionId = session.id;
        setSessionId(currentSessionId);
        console.log('Started new session:', currentSessionId);
      }

      console.log('About to send chat message with sessionId:', currentSessionId);
      const response = await apiClient.sendChatMessage({
        sessionId: currentSessionId,
        message: userMessage.text,
      });

      console.log('Chat response:', response);

      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: response.assistant,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);

      if (response.done) {
        setIsComplete(true);
        if (response.downloadUrl) {
          setDownloadUrl(response.downloadUrl);
          toast.success('Document generation complete! You can now download your document.');
        }
      }
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Failed to send message. Please try again.');
      
      // Add error message to chat
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: 'Sorry, there was an error processing your message. Please try again.',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleDownload = () => {
    if (downloadUrl) {
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = 'generated_document.docx';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  const handleTemplateSelect = async (template: TemplateMeta) => {
    console.log('Selecting template:', template);
    setSelectedTemplate(template);
    setMessages([]);
    setIsComplete(false);
    setDownloadUrl(null);
    setSessionId(null);

    try {
      console.log('Starting chat session for template:', template.id);
      const session = await apiClient.startChatSession(template.id);
      console.log('Chat session started:', session);
      console.log('Session ID from response:', session.id);
      
      setSessionId(session.id);
      console.log('Session ID set in state:', session.id);
      
      // Add the first assistant message
      const firstMessage: ChatMessage = {
        id: '1',
        sender: 'assistant',
        text: session.messages[0]?.text || 'Hello! I\'m here to help you generate your document. Let\'s get started.',
        timestamp: new Date(),
      };
      setMessages([firstMessage]);
      
      toast.success(`Started chat for ${template.name}`);
    } catch (error) {
      console.error('Error starting chat session:', error);
      toast.error('Failed to start chat session. Please try again.');
    }
  };

  const resetChat = () => {
    console.log('Resetting chat');
    setMessages([]);
    setIsComplete(false);
    setDownloadUrl(null);
    setSessionId(null);
    setInput('');
  };

  if (initializing) {
    return (
      <div className="flex items-center justify-center h-[calc(100vh-200px)]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading chat system...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto h-[calc(100vh-200px)] flex flex-col">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="mb-6"
      >
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">AI Chat Assistant</h1>
            <p className="text-gray-600">Chat with AI to generate your legal documents</p>
          </div>
          <div className="flex items-center space-x-2">
            <Sparkles className="w-5 h-5 text-purple-600" />
            <span className="text-sm text-gray-600">Powered by ChatGPT</span>
          </div>
        </div>
      </motion.div>

      {/* Template Selection */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="mb-6"
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Select Document Type</h2>
          {sessionId && (
            <button
              onClick={resetChat}
              className="text-sm text-gray-500 hover:text-gray-700 underline"
            >
              Start New Chat
            </button>
          )}
        </div>
        <div className="flex space-x-2 overflow-x-auto pb-2">
          {templates.map((template) => (
            <button
              key={template.id}
              onClick={() => handleTemplateSelect(template)}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg border transition-all duration-200 whitespace-nowrap ${
                selectedTemplate?.id === template.id
                  ? 'border-primary-500 bg-primary-50 text-primary-700'
                  : 'border-gray-200 hover:border-primary-300 text-gray-700'
              }`}
            >
              <FileText className="w-4 h-4" />
              <span className="text-sm font-medium">{template.name}</span>
            </button>
          ))}
        </div>
      </motion.div>

      {/* Chat Container */}
      <div className="flex-1 bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 && !sessionId && (
            <div className="flex items-center justify-center h-full">
              <div className="text-center">
                <MessageSquare className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">Select a document type to start chatting</p>
              </div>
            </div>
          )}

          <AnimatePresence>
            {messages.map((message, index) => (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
                className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className={`flex items-start space-x-3 max-w-xs lg:max-w-md ${
                  message.sender === 'user' ? 'flex-row-reverse space-x-reverse' : ''
                }`}>
                  <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                    message.sender === 'user' 
                      ? 'bg-primary-600' 
                      : 'bg-gray-100'
                  }`}>
                    {message.sender === 'user' ? (
                      <User className="w-4 h-4 text-white" />
                    ) : (
                      <Bot className="w-4 h-4 text-gray-600" />
                    )}
                  </div>
                  <div className={`px-4 py-2 rounded-lg ${
                    message.sender === 'user'
                      ? 'bg-primary-600 text-white'
                      : 'bg-gray-100 text-gray-900'
                  }`}>
                    <p className="text-sm">{message.text}</p>
                    <p className={`text-xs mt-1 ${
                      message.sender === 'user' ? 'text-primary-100' : 'text-gray-500'
                    }`}>
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          {loading && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex justify-start"
            >
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center">
                  <Bot className="w-4 h-4 text-gray-600" />
                </div>
                <div className="px-4 py-2 rounded-lg bg-gray-100">
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="border-t border-gray-200 p-4">
          <div className="flex space-x-3">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              className="flex-1 input-field"
              disabled={loading || isComplete}
            />
            <button
              onClick={handleSendMessage}
              disabled={!input.trim() || loading || isComplete}
              className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Download Section */}
      {isComplete && downloadUrl && (
        <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold text-green-800">
                ✅ Document Generation Complete!
              </h3>
              <p className="text-green-600 mt-1">
                Your Services Agreement has been generated successfully.
              </p>
            </div>
            <button
              onClick={handleDownload}
              className="btn-primary bg-green-600 hover:bg-green-700 text-white px-6 py-3 rounded-lg flex items-center gap-2"
            >
              <Download className="w-5 h-5" />
              Download Document
            </button>
          </div>
        </div>
      )}

      {/* Debug Info (only in development) */}
      {process.env.NODE_ENV === 'development' && (
        <div className="mt-4 p-4 bg-gray-100 rounded-lg text-xs">
          <p><strong>Debug Info:</strong></p>
          <p>Session ID: {sessionId || 'None'}</p>
          <p>Selected Template: {selectedTemplate?.name || 'None'}</p>
          <p>Messages Count: {messages.length}</p>
          <p>Loading: {loading ? 'Yes' : 'No'}</p>
          <p>Complete: {isComplete ? 'Yes' : 'No'}</p>
          <p>Initializing: {initializing ? 'Yes' : 'No'}</p>
          
          {/* Test buttons */}
          <div className="mt-2 space-x-2">
            <button
              onClick={async () => {
                try {
                  const response = await fetch('http://localhost:8000/health');
                  const data = await response.json();
                  console.log('Health check:', data);
                  toast.success('Backend is healthy!');
                } catch (error) {
                  console.error('Health check failed:', error);
                  toast.error('Backend health check failed');
                }
              }}
              className="px-2 py-1 bg-blue-500 text-white rounded text-xs"
            >
              Test Backend
            </button>
            
            <button
              onClick={async () => {
                try {
                  const response = await fetch('http://localhost:8000/debug/sessions');
                  const data = await response.json();
                  console.log('Sessions:', data);
                  toast.success(`Active sessions: ${data.active_sessions}`);
                } catch (error) {
                  console.error('Sessions check failed:', error);
                  toast.error('Sessions check failed');
                }
              }}
              className="px-2 py-1 bg-green-500 text-white rounded text-xs"
            >
              Check Sessions
            </button>
          </div>
        </div>
      )}
    </div>
  );
} 