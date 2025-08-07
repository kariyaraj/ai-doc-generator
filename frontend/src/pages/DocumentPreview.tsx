import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Download, 
  Eye, 
  FileText, 
  ArrowLeft,
  Share,
  Printer
} from 'lucide-react';
import { useParams, Link } from 'react-router-dom';
import toast from 'react-hot-toast';

import { DocumentPreview as DocumentPreviewType } from '../types';
import { apiClient } from '../api';

export default function DocumentPreview() {
  const { documentId } = useParams<{ documentId: string }>();
  const [document, setDocument] = useState<DocumentPreviewType | null>(null);
  const [loading, setLoading] = useState(true);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  useEffect(() => {
    if (documentId) {
      loadDocument();
    }
  }, [documentId]);

  const loadDocument = async () => {
    try {
      setLoading(true);
      const doc = await apiClient.getDocumentPreview(documentId!);
      setDocument(doc);
      
      // Create preview URL for the document
      const response = await apiClient.downloadDocument(doc.id);
      const url = URL.createObjectURL(response);
      setPreviewUrl(url);
    } catch (error) {
      toast.error('Failed to load document preview');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (document) {
      const link = document.createElement('a');
      link.href = document.downloadUrl;
      link.download = document.name;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  const handlePrint = () => {
    if (previewUrl) {
      const printWindow = window.open(previewUrl, '_blank');
      if (printWindow) {
        printWindow.print();
      }
    }
  };

  const handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: document?.name || 'Generated Document',
        url: window.location.href,
      });
    } else {
      navigator.clipboard.writeText(window.location.href);
      toast.success('Link copied to clipboard');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading document preview...</p>
        </div>
      </div>
    );
  }

  if (!document) {
    return (
      <div className="text-center py-12">
        <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Document Not Found</h2>
        <p className="text-gray-600 mb-4">The document you're looking for doesn't exist or has been removed.</p>
        <Link to="/" className="btn-primary">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="flex items-center justify-between"
      >
        <div className="flex items-center space-x-4">
          <Link to="/" className="btn-secondary">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{document.name}</h1>
            <p className="text-gray-600">
              Generated on {document.createdAt.toLocaleDateString()}
            </p>
          </div>
        </div>
        
        <div className="flex space-x-2">
          <button
            onClick={handleShare}
            className="btn-secondary flex items-center"
          >
            <Share className="w-4 h-4 mr-2" />
            Share
          </button>
          <button
            onClick={handlePrint}
            className="btn-secondary flex items-center"
          >
            <Printer className="w-4 h-4 mr-2" />
            Print
          </button>
          <button
            onClick={handleDownload}
            className="btn-primary flex items-center"
          >
            <Download className="w-4 h-4 mr-2" />
            Download
          </button>
        </div>
      </motion.div>

      {/* Document Preview */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="card"
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Document Preview</h2>
          <div className="flex items-center space-x-2 text-sm text-gray-500">
            <Eye className="w-4 h-4" />
            <span>Preview Mode</span>
          </div>
        </div>

        {previewUrl ? (
          <div className="border border-gray-200 rounded-lg overflow-hidden">
            <iframe
              src={previewUrl}
              className="w-full h-[800px]"
              title="Document Preview"
            />
          </div>
        ) : (
          <div className="text-center py-12">
            <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">Preview not available</p>
          </div>
        )}
      </motion.div>

      {/* Document Details */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="grid grid-cols-1 md:grid-cols-2 gap-6"
      >
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Document Information</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">Name:</span>
              <span className="font-medium">{document.name}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Created:</span>
              <span className="font-medium">
                {document.createdAt.toLocaleDateString()} at {document.createdAt.toLocaleTimeString()}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Status:</span>
              <span className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs font-medium">
                Complete
              </span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button
              onClick={handleDownload}
              className="w-full btn-primary flex items-center justify-center"
            >
              <Download className="w-4 h-4 mr-2" />
              Download Document
            </button>
            <button
              onClick={handlePrint}
              className="w-full btn-secondary flex items-center justify-center"
            >
              <Printer className="w-4 h-4 mr-2" />
              Print Document
            </button>
            <button
              onClick={handleShare}
              className="w-full btn-secondary flex items-center justify-center"
            >
              <Share className="w-4 h-4 mr-2" />
              Share Document
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  );
} 