import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  FileText, 
  MessageSquare, 
  Download, 
  Clock, 
  TrendingUp,
  Plus,
  Search,
  Sparkles
} from 'lucide-react';
import { Link } from 'react-router-dom';
import toast from 'react-hot-toast';

import { TemplateMeta } from '../types';
import { apiClient } from '../api';

const stats = [
  { name: 'Documents Generated', value: '24', icon: FileText, color: 'bg-blue-500' },
  { name: 'Chat Sessions', value: '12', icon: MessageSquare, color: 'bg-green-500' },
  { name: 'Downloads', value: '18', icon: Download, color: 'bg-purple-500' },
  { name: 'Active Sessions', value: '3', icon: Clock, color: 'bg-orange-500' },
];

const recentDocuments = [
  { id: '1', name: 'Services Agreement - ACME Corp', date: '2024-01-15', status: 'completed' },
  { id: '2', name: 'NDA - TechStart Inc', date: '2024-01-14', status: 'completed' },
  { id: '3', name: 'Employment Contract - John Doe', date: '2024-01-13', status: 'draft' },
];

export default function Dashboard() {
  const [templates, setTemplates] = useState<TemplateMeta[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTemplates();
  }, []);

  const loadTemplates = async () => {
    try {
      const data = await apiClient.fetchTemplates();
      setTemplates(data);
    } catch (error) {
      toast.error('Failed to load templates');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Welcome Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center"
      >
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Welcome to LegalDoc AI
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Generate professional legal documents with AI assistance. Choose from our templates
          or chat with our AI to create custom documents tailored to your needs.
        </p>
      </motion.div>

      {/* Stats Grid */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
      >
        {stats.map((stat, index) => (
          <motion.div
            key={stat.name}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
            className="card hover:shadow-md transition-shadow duration-200"
          >
            <div className="flex items-center">
              <div className={`p-3 rounded-lg ${stat.color}`}>
                <stat.icon className="w-6 h-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
              </div>
            </div>
          </motion.div>
        ))}
      </motion.div>

      {/* Quick Actions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="grid grid-cols-1 md:grid-cols-2 gap-6"
      >
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <Link
              to="/enhanced"
              className="flex items-center p-3 rounded-lg border-2 border-blue-200 hover:border-blue-300 bg-gradient-to-r from-blue-50 to-indigo-50 hover:from-blue-100 hover:to-indigo-100 transition-all duration-200"
            >
              <Sparkles className="w-5 h-5 text-blue-600 mr-3" />
              <div>
                <span className="font-medium text-blue-900">Enhanced AI Processor</span>
                <p className="text-xs text-blue-600">New! Section-by-section AI enhancement</p>
              </div>
            </Link>
            <Link
              to="/generate"
              className="flex items-center p-3 rounded-lg border border-gray-200 hover:border-primary-300 hover:bg-primary-50 transition-colors duration-200"
            >
              <Plus className="w-5 h-5 text-primary-600 mr-3" />
              <span className="font-medium">Create New Document</span>
            </Link>
            <Link
              to="/chat"
              className="flex items-center p-3 rounded-lg border border-gray-200 hover:border-primary-300 hover:bg-primary-50 transition-colors duration-200"
            >
              <MessageSquare className="w-5 h-5 text-primary-600 mr-3" />
              <span className="font-medium">Start AI Chat</span>
            </Link>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Documents</h3>
          <div className="space-y-3">
            {recentDocuments.map((doc) => (
              <div
                key={doc.id}
                className="flex items-center justify-between p-3 rounded-lg bg-gray-50"
              >
                <div>
                  <p className="font-medium text-gray-900">{doc.name}</p>
                  <p className="text-sm text-gray-500">{doc.date}</p>
                </div>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                  doc.status === 'completed' 
                    ? 'bg-green-100 text-green-800' 
                    : 'bg-yellow-100 text-yellow-800'
                }`}>
                  {doc.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Templates Overview */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.3 }}
        className="card"
      >
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-lg font-semibold text-gray-900">Available Templates</h3>
          <Link
            to="/generate"
            className="btn-primary flex items-center"
          >
            <Plus className="w-4 h-4 mr-2" />
            View All
          </Link>
        </div>
        
        {loading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {templates.slice(0, 6).map((template) => (
              <motion.div
                key={template.id}
                whileHover={{ scale: 1.02 }}
                className="p-4 border border-gray-200 rounded-lg hover:border-primary-300 hover:shadow-sm transition-all duration-200"
              >
                <div className="flex items-center mb-2">
                  <FileText className="w-5 h-5 text-primary-600 mr-2" />
                  <h4 className="font-medium text-gray-900">{template.name}</h4>
                </div>
                <p className="text-sm text-gray-600 mb-3">{template.description}</p>
                <Link
                  to={`/generate?template=${template.id}`}
                  className="text-primary-600 hover:text-primary-700 text-sm font-medium"
                >
                  Use Template →
                </Link>
              </motion.div>
            ))}
          </div>
        )}
      </motion.div>
    </div>
  );
} 