import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Bot, User, Loader2 } from 'lucide-react';
import { ChatContext } from '../types';

interface Message {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  isLoading?: boolean;
}

interface EnhancedChatInterfaceProps {
  context: ChatContext;
  onDataCollected: (data: Record<string, any>) => void;
  onComplete: () => void;
  disabled?: boolean;
}

const FIELD_PROMPTS: Record<string, string> = {
  'clientInfo.name': 'What is the name of your client or company?',
  'clientInfo.address': 'What is the client\'s complete address?',
  'clientInfo.contactPerson': 'Who is the main contact person for this agreement?',
  'clientInfo.email': 'What is the client\'s email address?',
  'clientInfo.phone': 'What is the client\'s phone number?',
  'serviceDetails.description': 'Please describe the services you will be providing:',
  'serviceDetails.scope': 'What is the specific scope of work for this project?',
  'serviceDetails.deliverables': 'What are the expected deliverables for this project?',
  'serviceDetails.timeline': 'What is the expected timeline for completion?',
  'terms.paymentTerms': 'What are the payment terms (e.g., Net 30 days, upfront payment)?',
  'terms.duration': 'What is the duration of this agreement?',
  'terms.terminationClause': 'What are the terms for terminating this agreement?',
  'terms.governingLaw': 'Which state or jurisdiction\'s laws will govern this agreement?'
};

const FIELD_LABELS: Record<string, string> = {
  'clientInfo.name': 'Client Name',
  'clientInfo.address': 'Client Address',
  'clientInfo.contactPerson': 'Contact Person',
  'clientInfo.email': 'Email Address',
  'clientInfo.phone': 'Phone Number',
  'serviceDetails.description': 'Service Description',
  'serviceDetails.scope': 'Scope of Work',
  'serviceDetails.deliverables': 'Deliverables',
  'serviceDetails.timeline': 'Timeline',
  'terms.paymentTerms': 'Payment Terms',
  'terms.duration': 'Agreement Duration',
  'terms.terminationClause': 'Termination Terms',
  'terms.governingLaw': 'Governing Law'
};

export default function EnhancedChatInterface({
  context,
  onDataCollected,
  onComplete,
  disabled = false
}: EnhancedChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [currentInput, setCurrentInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentFieldIndex, setCurrentFieldIndex] = useState(0);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Start the conversation
    if (messages.length === 0 && context.remainingFields.length > 0) {
      const firstField = context.remainingFields[0];
      const prompt = FIELD_PROMPTS[firstField] || `Please provide information for ${firstField}:`;
      
      setMessages([{
        id: '1',
        sender: 'assistant',
        content: `Hello! I'll help you create your ${context.documentType}. Let's start by gathering some information.\n\n${prompt}`,
        timestamp: new Date()
      }]);
    }
  }, [context, messages.length]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentInput.trim() || isLoading || disabled) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      sender: 'user',
      content: currentInput.trim(),
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setCurrentInput('');
    setIsLoading(true);

    try {
      // Process the user's input
      const currentField = context.remainingFields[currentFieldIndex];
      const newData = { ...context.collectedData };
      
      // Set the field value using dot notation
      const fieldParts = currentField.split('.');
      if (fieldParts.length === 2) {
        if (!newData[fieldParts[0]]) newData[fieldParts[0]] = {};
        newData[fieldParts[0]][fieldParts[1]] = userMessage.content;
      } else {
        newData[currentField] = userMessage.content;
      }

      onDataCollected(newData);

      // Move to next field
      const nextFieldIndex = currentFieldIndex + 1;
      
      if (nextFieldIndex >= context.remainingFields.length) {
        // All fields collected
        const completionMessage: Message = {
          id: (Date.now() + 1).toString(),
          sender: 'assistant',
          content: 'Perfect! I have collected all the necessary information. I\'ll now process your services agreement with AI-enhanced content. This may take a few moments...',
          timestamp: new Date()
        };
        
        setMessages(prev => [...prev, completionMessage]);
        setTimeout(() => onComplete(), 1500);
      } else {
        // Ask for next field
        const nextField = context.remainingFields[nextFieldIndex];
        const nextPrompt = FIELD_PROMPTS[nextField] || `Please provide information for ${nextField}:`;
        
        const assistantMessage: Message = {
          id: (Date.now() + 1).toString(),
          sender: 'assistant',
          content: `Thank you! Next, I need:\n\n${nextPrompt}`,
          timestamp: new Date()
        };
        
        setMessages(prev => [...prev, assistantMessage]);
        setCurrentFieldIndex(nextFieldIndex);
      }
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        content: 'Sorry, there was an error processing your response. Please try again.',
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const progress = ((currentFieldIndex) / context.remainingFields.length) * 100;

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-lg overflow-hidden">
      {/* Progress Bar */}
      <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-2">
          <h3 className="text-lg font-semibold text-gray-900">Document Information</h3>
          <span className="text-sm text-gray-600">
            {Math.min(currentFieldIndex + 1, context.remainingFields.length)} of {context.remainingFields.length}
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <motion.div
            className="bg-blue-500 h-2 rounded-full"
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
      </div>

      {/* Messages */}
      <div className="h-96 overflow-y-auto p-6 space-y-4">
        <AnimatePresence>
          {messages.map((message) => (
            <motion.div
              key={message.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
              className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div className={`flex items-start space-x-3 max-w-xs lg:max-w-md ${
                message.sender === 'user' ? 'flex-row-reverse space-x-reverse' : ''
              }`}>
                <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                  message.sender === 'user' 
                    ? 'bg-blue-500' 
                    : 'bg-gray-100'
                }`}>
                  {message.sender === 'user' ? (
                    <User className="w-4 h-4 text-white" />
                  ) : (
                    <Bot className="w-4 h-4 text-gray-600" />
                  )}
                </div>
                
                <div className={`rounded-2xl px-4 py-3 ${
                  message.sender === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-100 text-gray-900'
                }`}>
                  <p className="text-sm whitespace-pre-wrap leading-relaxed">
                    {message.content}
                  </p>
                  <p className={`text-xs mt-1 ${
                    message.sender === 'user' ? 'text-blue-100' : 'text-gray-500'
                  }`}>
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </p>
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {isLoading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex justify-start"
          >
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center">
                <Bot className="w-4 h-4 text-gray-600" />
              </div>
              <div className="bg-gray-100 rounded-2xl px-4 py-3">
                <div className="flex items-center space-x-2">
                  <Loader2 className="w-4 h-4 animate-spin text-gray-600" />
                  <span className="text-sm text-gray-600">Processing...</span>
                </div>
              </div>
            </div>
          </motion.div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <div className="border-t border-gray-200 p-4">
        <form onSubmit={handleSubmit} className="flex space-x-3">
          <input
            type="text"
            value={currentInput}
            onChange={(e) => setCurrentInput(e.target.value)}
            placeholder={
              currentFieldIndex < context.remainingFields.length
                ? `Enter ${FIELD_LABELS[context.remainingFields[currentFieldIndex]] || 'information'}...`
                : 'Type your message...'
            }
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={disabled || isLoading || currentFieldIndex >= context.remainingFields.length}
          />
          <motion.button
            type="submit"
            disabled={disabled || isLoading || !currentInput.trim() || currentFieldIndex >= context.remainingFields.length}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors duration-200"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </motion.button>
        </form>
      </div>
    </div>
  );
}