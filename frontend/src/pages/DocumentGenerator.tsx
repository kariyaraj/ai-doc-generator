import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  FileText, 
  MessageSquare, 
  Download, 
  Eye,
  Send,
  Sparkles,
  CheckCircle,
  AlertCircle
} from 'lucide-react';
import { useSearchParams } from 'react-router-dom';
import toast from 'react-hot-toast';

import { TemplateMeta, GenerateDocumentRequest } from '../types';
import { apiClient } from '../api';

export default function DocumentGenerator() {
  const [searchParams] = useSearchParams();
  const [templates, setTemplates] = useState<TemplateMeta[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateMeta | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const [useChatGPT, setUseChatGPT] = useState(false);
  const [generatedDocument, setGeneratedDocument] = useState<{ url: string; name: string } | null>(null);
  const [chatMode, setChatMode] = useState(false);

  useEffect(() => {
    loadTemplates();
  }, []);

  useEffect(() => {
    const templateId = searchParams.get('template');
    if (templateId && templates.length > 0) {
      const template = templates.find(t => t.id === templateId);
      if (template) {
        setSelectedTemplate(template);
      }
    }
  }, [searchParams, templates]);

  const loadTemplates = async () => {
    try {
      const data = await apiClient.fetchTemplates();
      setTemplates(data);
      if (data.length > 0 && !selectedTemplate) {
        setSelectedTemplate(data[0]);
      }
    } catch (error) {
      toast.error('Failed to load templates');
    }
  };

  const handleAnswerChange = (question: string, value: string) => {
    setAnswers(prev => ({
      ...prev,
      [question]: value
    }));
  };

  const handleGenerateDocument = async () => {
    if (!selectedTemplate) return;

    setLoading(true);
    try {
      const request: GenerateDocumentRequest = {
        templateId: selectedTemplate.id,
        answers,
        useChatGPT
      };

      const blob = await apiClient.generateDocument(request);
      const url = URL.createObjectURL(blob);
      const name = `${selectedTemplate.name}_${new Date().toISOString().split('T')[0]}.docx`;
      
      setGeneratedDocument({ url, name });
      toast.success('Document generated successfully!');
    } catch (error) {
      toast.error('Failed to generate document');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (generatedDocument) {
      const link = document.createElement('a');
      link.href = generatedDocument.url;
      link.download = generatedDocument.name;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  const isFormValid = selectedTemplate && 
    selectedTemplate.questions.every(q => answers[q] && answers[q].trim() !== '');

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center"
      >
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Document Generator
        </h1>
        <p className="text-gray-600">
          Choose a template and fill in the details to generate your legal document
        </p>
      </motion.div>

      {/* Template Selection */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="card"
      >
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Select Template</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {templates.map((template) => (
            <motion.div
              key={template.id}
              whileHover={{ scale: 1.02 }}
              className={`p-4 border rounded-lg cursor-pointer transition-all duration-200 ${
                selectedTemplate?.id === template.id
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-gray-200 hover:border-primary-300'
              }`}
              onClick={() => setSelectedTemplate(template)}
            >
              <div className="flex items-center mb-2">
                <FileText className="w-5 h-5 text-primary-600 mr-2" />
                <h3 className="font-medium text-gray-900">{template.name}</h3>
              </div>
              <p className="text-sm text-gray-600 mb-2">{template.description}</p>
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500">{template.category}</span>
                {selectedTemplate?.id === template.id && (
                  <CheckCircle className="w-4 h-4 text-primary-600" />
                )}
              </div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* ChatGPT Toggle */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="card"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Sparkles className="w-5 h-5 text-purple-600" />
            <div>
              <h3 className="font-medium text-gray-900">AI Enhancement</h3>
              <p className="text-sm text-gray-600">Use ChatGPT to improve document content</p>
            </div>
          </div>
          <label className="relative inline-flex items-center cursor-pointer">
            <input
              type="checkbox"
              className="sr-only peer"
              checked={useChatGPT}
              onChange={(e) => setUseChatGPT(e.target.checked)}
            />
            <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
          </label>
        </div>
      </motion.div>

      {/* Form */}
      {selectedTemplate && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="card"
        >
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold text-gray-900">
              {selectedTemplate.name} Details
            </h2>
            <button
              onClick={() => setChatMode(!chatMode)}
              className="btn-secondary flex items-center"
            >
              <MessageSquare className="w-4 h-4 mr-2" />
              {chatMode ? 'Form Mode' : 'Chat Mode'}
            </button>
          </div>

          {chatMode ? (
            <div className="text-center py-8">
              <MessageSquare className="w-12 h-12 text-primary-600 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">Chat Mode</h3>
              <p className="text-gray-600 mb-4">
                Switch to chat mode for a conversational experience
              </p>
              <button
                onClick={() => window.location.href = '/chat'}
                className="btn-primary"
              >
                Go to Chat
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {selectedTemplate.questions.map((question, index) => (
                <motion.div
                  key={question}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.3, delay: index * 0.1 }}
                >
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    {question}
                  </label>
                  <input
                    type="text"
                    value={answers[question] || ''}
                    onChange={(e) => handleAnswerChange(question, e.target.value)}
                    className="input-field"
                    placeholder={`Enter ${question.toLowerCase()}`}
                  />
                </motion.div>
              ))}
            </div>
          )}
        </motion.div>
      )}

      {/* Generate Button */}
      {selectedTemplate && !chatMode && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
          className="flex justify-center"
        >
          <button
            onClick={handleGenerateDocument}
            disabled={!isFormValid || loading}
            className="btn-primary flex items-center px-8 py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                Generating...
              </>
            ) : (
              <>
                <FileText className="w-5 h-5 mr-2" />
                Generate Document
              </>
            )}
          </button>
        </motion.div>
      )}

      {/* Generated Document */}
      {generatedDocument && (
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
          className="card bg-green-50 border-green-200"
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <CheckCircle className="w-6 h-6 text-green-600" />
              <div>
                <h3 className="font-medium text-gray-900">Document Generated!</h3>
                <p className="text-sm text-gray-600">{generatedDocument.name}</p>
              </div>
            </div>
            <div className="flex space-x-2">
              <button
                onClick={handleDownload}
                className="btn-primary flex items-center"
              >
                <Download className="w-4 h-4 mr-2" />
                Download
              </button>
              <button
                onClick={() => window.open(generatedDocument.url, '_blank')}
                className="btn-secondary flex items-center"
              >
                <Eye className="w-4 h-4 mr-2" />
                Preview
              </button>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
} 