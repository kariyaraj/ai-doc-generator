import { Routes, Route } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FileText, MessageSquare, Settings, Home, Sparkles } from 'lucide-react';
import toast from 'react-hot-toast';

import Dashboard from './pages/Dashboard';
import ChatPage from './pages/ChatPage';
import DocumentGenerator from './pages/DocumentGenerator';
import DocumentPreview from './pages/DocumentPreview';
import SettingsPage from './pages/SettingsPage';
import EnhancedDocumentProcessor from './pages/EnhancedDocumentProcessor';
import { useEffect } from 'react';

const navigation = [
  { name: 'Dashboard', href: '/', icon: Home },
  { name: 'Enhanced Processor', href: '/enhanced', icon: Sparkles },
  { name: 'Document Generator', href: '/generate', icon: FileText },
  { name: 'Chat Assistant', href: '/chat', icon: MessageSquare },
  { name: 'Settings', href: '/settings', icon: Settings },
];

export default function App() {
  useEffect(() => {
    // Check backend health and show appropriate notification
    const checkBackendHealth = async () => {
      try {
        console.log('🔍 Checking backend health...');
        const response = await fetch('http://localhost:8000/health');
        if (response.ok) {
          const data = await response.json();
          console.log('✅ Backend health check:', data);
          
          if (data.services?.document_processor === 'active') {
            toast.success('🚀 Enhanced Document Processor ready! (Backend Connected)', {
              duration: 4000,
            });
          } else {
            toast.success('🚀 Enhanced Document Processor ready! (Backend Available)', {
              duration: 4000,
            });
          }
        } else {
          throw new Error('Backend not responding');
        }
      } catch (error) {
        console.warn('⚠️ Backend not available, using demo mode:', error);
        toast.success('🚀 Enhanced Document Processor ready! (Demo Mode)', {
          duration: 4000,
        });
      }
    };

    setTimeout(checkBackendHealth, 1000);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <motion.div 
              className="flex items-center space-x-3"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5 }}
            >
              <div className="flex-shrink-0">
                <div className="w-8 h-8 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-lg flex items-center justify-center">
                  <FileText className="w-5 h-5 text-white" />
                </div>
              </div>
              <h1 className="text-xl font-bold text-gray-900">LegalDoc AI</h1>
            </motion.div>
            
            <nav className="hidden md:flex space-x-8">
              {navigation.map((item) => (
                <a
                  key={item.name}
                  href={item.href}
                  className="text-gray-500 hover:text-gray-900 px-3 py-2 rounded-md text-sm font-medium transition-colors duration-200"
                >
                  {item.name}
                </a>
              ))}
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
        >
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/enhanced" element={<EnhancedDocumentProcessor />} />
            <Route path="/generate" element={<DocumentGenerator />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/preview/:documentId" element={<DocumentPreview />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </motion.div>
      </main>

      {/* Mobile Navigation */}
      <div className="md:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200">
        <div className="flex justify-around py-2">
          {navigation.map((item) => (
            <a
              key={item.name}
              href={item.href}
              className="flex flex-col items-center p-2 text-gray-500 hover:text-gray-900"
            >
              <item.icon className="w-5 h-5" />
              <span className="text-xs mt-1">{item.name}</span>
            </a>
          ))}
        </div>
      </div>
    </div>
  );
} 