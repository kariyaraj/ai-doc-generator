import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Download, FileText, File, BarChart3, Loader2, ExternalLink, CheckCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import { apiClient } from '../api';

interface DownloadOptionsProps {
  processingId: string;
  availableFiles: {
    docx?: string;
    pdf?: string;
    report?: string;
  };
  validationResults?: {
    overallScore: string;
    recommendations: string[];
    criticalIssues: string[];
  };
  documentSummary?: string;
  disabled?: boolean;
}

interface DownloadState {
  docx: boolean;
  pdf: boolean;
  report: boolean;
}

export default function DownloadOptions({
  processingId,
  availableFiles,
  validationResults,
  documentSummary,
  disabled = false
}: DownloadOptionsProps) {
  const [downloading, setDownloading] = useState<DownloadState>({
    docx: false,
    pdf: false,
    report: false
  });

  const downloadFile = async (fileType: 'docx' | 'pdf' | 'report', fileName: string) => {
    try {
      setDownloading(prev => ({ ...prev, [fileType]: true }));
      
      // For demo mode, simulate download with a delay
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      // Create a mock file for demonstration
      let content = '';
      let mimeType = '';
      
      if (fileType === 'docx') {
        content = 'This would be your enhanced DOCX document with AI-generated content...';
        mimeType = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document';
      } else if (fileType === 'pdf') {
        content = 'This would be your enhanced PDF document with professional formatting...';
        mimeType = 'application/pdf';
      } else {
        content = JSON.stringify({
          processing_id: processingId,
          status: 'completed',
          sections_processed: 8,
          validation_score: '9/10',
          recommendations: ['Document is excellent'],
          demo_mode: true
        }, null, 2);
        mimeType = 'application/json';
      }
      
      const blob = new Blob([content], { type: mimeType });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = fileName;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success(`${fileType.toUpperCase()} downloaded successfully! (Demo Mode)`);
    } catch (error) {
      console.error(`Download failed:`, error);
      toast.error(`Failed to download ${fileType.toUpperCase()}. Please try again.`);
    } finally {
      setDownloading(prev => ({ ...prev, [fileType]: false }));
    }
  };

  const downloadButtons = [
    {
      type: 'docx' as const,
      label: 'Word Document',
      description: 'Enhanced DOCX with AI-generated content',
      icon: FileText,
      color: 'blue',
      available: !!availableFiles.docx
    },
    {
      type: 'pdf' as const,
      label: 'PDF Document',
      description: 'Professional PDF format for sharing',
      icon: File,
      color: 'red',
      available: !!availableFiles.pdf
    },
    {
      type: 'report' as const,
      label: 'Processing Report',
      description: 'Detailed analysis and validation results',
      icon: BarChart3,
      color: 'green',
      available: !!availableFiles.report
    }
  ];

  const getColorClasses = (color: string, isDownloading: boolean, available: boolean) => {
    if (!available) {
      return 'bg-gray-100 text-gray-400 border-gray-200 cursor-not-allowed';
    }
    
    if (isDownloading) {
      return `bg-${color}-100 text-${color}-700 border-${color}-300`;
    }
    
    return `bg-white text-${color}-600 border-${color}-200 hover:bg-${color}-50 hover:border-${color}-300`;
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-lg p-6">
      {/* Header */}
      <div className="mb-6">
        <h3 className="text-xl font-semibold text-gray-900 mb-2">Download Your Document</h3>
        <p className="text-gray-600">
          Your enhanced legal document is ready. Choose your preferred format below.
        </p>
      </div>

      {/* Document Summary */}
      {documentSummary && (
        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <h4 className="font-medium text-blue-800 mb-2 flex items-center">
            <FileText className="w-4 h-4 mr-2" />
            Document Summary
          </h4>
          <p className="text-sm text-blue-700 leading-relaxed">
            {documentSummary}
          </p>
        </div>
      )}

      {/* Validation Results */}
      {validationResults && (
        <div className="mb-6 space-y-4">
          {/* Overall Score */}
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div className="flex items-center space-x-3">
              <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
                validationResults.overallScore.includes('8') || validationResults.overallScore.includes('9') || validationResults.overallScore.includes('10')
                  ? 'bg-green-100 text-green-600'
                  : validationResults.overallScore.includes('6') || validationResults.overallScore.includes('7')
                  ? 'bg-yellow-100 text-yellow-600'
                  : 'bg-red-100 text-red-600'
              }`}>
                <CheckCircle className="w-5 h-5" />
              </div>
              <div>
                <h4 className="font-medium text-gray-900">Validation Score</h4>
                <p className="text-sm text-gray-600">Overall document quality</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-2xl font-bold text-gray-900">
                {validationResults.overallScore}
              </div>
            </div>
          </div>

          {/* Recommendations */}
          {validationResults.recommendations && validationResults.recommendations.length > 0 && (
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <h4 className="font-medium text-green-800 mb-2">✅ Recommendations</h4>
              <ul className="text-sm text-green-700 space-y-1">
                {validationResults.recommendations.slice(0, 3).map((rec, index) => (
                  <li key={index} className="flex items-start">
                    <span className="mr-2">•</span>
                    <span>{rec}</span>
                  </li>
                ))}
                {validationResults.recommendations.length > 3 && (
                  <li className="text-green-600 italic">
                    +{validationResults.recommendations.length - 3} more in detailed report
                  </li>
                )}
              </ul>
            </div>
          )}

          {/* Critical Issues */}
          {validationResults.criticalIssues && validationResults.criticalIssues.length > 0 && (
            <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
              <h4 className="font-medium text-red-800 mb-2">⚠️ Critical Issues</h4>
              <ul className="text-sm text-red-700 space-y-1">
                {validationResults.criticalIssues.slice(0, 2).map((issue, index) => (
                  <li key={index} className="flex items-start">
                    <span className="mr-2">•</span>
                    <span>{issue}</span>
                  </li>
                ))}
                {validationResults.criticalIssues.length > 2 && (
                  <li className="text-red-600 italic">
                    +{validationResults.criticalIssues.length - 2} more in detailed report
                  </li>
                )}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Download Buttons */}
      <div className="grid gap-4 md:grid-cols-3">
        {downloadButtons.map((button, index) => {
          const isDownloading = downloading[button.type];
          const Icon = button.icon;
          
          return (
            <motion.div
              key={button.type}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
            >
              <button
                onClick={() => button.available && downloadFile(button.type, `document_${processingId}.${button.type}`)}
                disabled={disabled || !button.available || isDownloading}
                className={`
                  w-full p-4 rounded-lg border-2 text-left transition-all duration-200
                  ${getColorClasses(button.color, isDownloading, button.available)}
                `}
              >
                <div className="flex items-center justify-between mb-3">
                  <Icon className="w-6 h-6" />
                  {isDownloading ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                  ) : button.available ? (
                    <Download className="w-5 h-5" />
                  ) : (
                    <ExternalLink className="w-5 h-5 opacity-50" />
                  )}
                </div>
                
                <h4 className="font-semibold mb-1">
                  {button.label}
                </h4>
                
                <p className="text-sm opacity-75">
                  {button.available ? button.description : 'Not available'}
                </p>
                
                {isDownloading && (
                  <div className="mt-2 text-xs opacity-75">
                    Downloading...
                  </div>
                )}
              </button>
            </motion.div>
          );
        })}
      </div>

      {/* Download All Button */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <motion.button
          onClick={async () => {
            for (const button of downloadButtons) {
              if (button.available && !downloading[button.type]) {
                await downloadFile(button.type, `document_${processingId}.${button.type}`);
                // Small delay between downloads
                await new Promise(resolve => setTimeout(resolve, 500));
              }
            }
          }}
          disabled={disabled || Object.values(downloading).some(Boolean) || !Object.values(availableFiles).some(Boolean)}
          className="w-full py-3 px-6 bg-gradient-to-r from-blue-500 to-green-500 text-white rounded-lg font-medium hover:from-blue-600 hover:to-green-600 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          <div className="flex items-center justify-center space-x-2">
            <Download className="w-5 h-5" />
            <span>Download All Available Files</span>
          </div>
        </motion.button>
      </div>
    </div>
  );
}