import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { CheckCircle, Clock, Loader2, FileText, AlertCircle } from 'lucide-react';
import { DocumentSection } from '../types';

interface ProcessingStep {
  id: string;
  title: string;
  description: string;
  status: 'pending' | 'processing' | 'completed' | 'error';
  section?: DocumentSection;
  result?: string;
}

interface SectionProcessingViewProps {
  steps: ProcessingStep[];
  currentStep: number;
  overallProgress: number;
  isProcessing: boolean;
  onStepClick?: (stepIndex: number) => void;
}

export default function SectionProcessingView({
  steps,
  currentStep,
  overallProgress,
  isProcessing,
  onStepClick
}: SectionProcessingViewProps) {
  const getStepIcon = (step: ProcessingStep, index: number) => {
    if (step.status === 'completed') {
      return <CheckCircle className="w-5 h-5 text-green-500" />;
    } else if (step.status === 'processing' || (isProcessing && index === currentStep)) {
      return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />;
    } else if (step.status === 'error') {
      return <AlertCircle className="w-5 h-5 text-red-500" />;
    } else {
      return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStepColor = (step: ProcessingStep, index: number) => {
    if (step.status === 'completed') {
      return 'border-green-500 bg-green-50';
    } else if (step.status === 'processing' || (isProcessing && index === currentStep)) {
      return 'border-blue-500 bg-blue-50';
    } else if (step.status === 'error') {
      return 'border-red-500 bg-red-50';
    } else if (index < currentStep) {
      return 'border-gray-300 bg-gray-50';
    } else {
      return 'border-gray-200 bg-white';
    }
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-lg p-6">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xl font-semibold text-gray-900">Document Processing</h3>
          <div className="flex items-center space-x-2">
            <FileText className="w-5 h-5 text-blue-500" />
            <span className="text-sm text-gray-600">
              Step {Math.min(currentStep + 1, steps.length)} of {steps.length}
            </span>
          </div>
        </div>
        
        {/* Overall Progress Bar */}
        <div className="w-full bg-gray-200 rounded-full h-3">
          <motion.div
            className="bg-gradient-to-r from-blue-500 to-green-500 h-3 rounded-full"
            initial={{ width: 0 }}
            animate={{ width: `${overallProgress}%` }}
            transition={{ duration: 0.5, ease: "easeOut" }}
          />
        </div>
        <div className="flex justify-between mt-2 text-sm text-gray-600">
          <span>Processing sections...</span>
          <span>{Math.round(overallProgress)}% complete</span>
        </div>
      </div>

      {/* Steps */}
      <div className="space-y-4">
        <AnimatePresence>
          {steps.map((step, index) => (
            <motion.div
              key={step.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
              className={`border-2 rounded-lg p-4 transition-all duration-200 ${getStepColor(step, index)} ${
                onStepClick ? 'cursor-pointer hover:shadow-md' : ''
              }`}
              onClick={() => onStepClick && onStepClick(index)}
            >
              <div className="flex items-start space-x-4">
                {/* Step Icon */}
                <div className="flex-shrink-0 mt-1">
                  {getStepIcon(step, index)}
                </div>

                {/* Step Content */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="text-lg font-medium text-gray-900">
                      {step.title}
                    </h4>
                    <span className={`
                      px-2 py-1 rounded-full text-xs font-medium
                      ${step.status === 'completed' ? 'bg-green-100 text-green-800' :
                        step.status === 'processing' || (isProcessing && index === currentStep) ? 'bg-blue-100 text-blue-800' :
                        step.status === 'error' ? 'bg-red-100 text-red-800' :
                        'bg-gray-100 text-gray-600'}
                    `}>
                      {step.status === 'processing' || (isProcessing && index === currentStep) ? 'Processing' :
                       step.status === 'completed' ? 'Completed' :
                       step.status === 'error' ? 'Error' : 'Pending'}
                    </span>
                  </div>
                  
                  <p className="text-sm text-gray-600 mb-3">
                    {step.description}
                  </p>

                  {/* Section Details */}
                  {step.section && (
                    <div className="bg-gray-50 rounded-lg p-3 mb-3">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-gray-700">
                          Section: {step.section.type}
                        </span>
                        <span className="text-xs text-gray-500">
                          Paragraphs {step.section.startParagraph}-{step.section.endParagraph}
                        </span>
                      </div>
                      <p className="text-xs text-gray-600 line-clamp-2">
                        {step.section.content.substring(0, 150)}...
                      </p>
                    </div>
                  )}

                  {/* Processing Result */}
                  {step.result && step.status === 'completed' && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: 'auto' }}
                      transition={{ duration: 0.3 }}
                      className="bg-green-50 border border-green-200 rounded-lg p-3"
                    >
                      <div className="flex items-center mb-2">
                        <CheckCircle className="w-4 h-4 text-green-500 mr-2" />
                        <span className="text-sm font-medium text-green-800">
                          Enhanced Content
                        </span>
                      </div>
                      <div className="text-sm text-green-700 bg-white rounded p-2 max-h-32 overflow-y-auto">
                        {step.result.substring(0, 200)}
                        {step.result.length > 200 && '...'}
                      </div>
                    </motion.div>
                  )}

                  {/* Error Details */}
                  {step.status === 'error' && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: 'auto' }}
                      transition={{ duration: 0.3 }}
                      className="bg-red-50 border border-red-200 rounded-lg p-3"
                    >
                      <div className="flex items-center mb-2">
                        <AlertCircle className="w-4 h-4 text-red-500 mr-2" />
                        <span className="text-sm font-medium text-red-800">
                          Processing Error
                        </span>
                      </div>
                      <p className="text-sm text-red-700">
                        Failed to process this section. Please try again or contact support.
                      </p>
                    </motion.div>
                  )}

                  {/* Current Processing Indicator */}
                  {(step.status === 'processing' || (isProcessing && index === currentStep)) && (
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="flex items-center space-x-2 text-blue-600 text-sm mt-2"
                    >
                      <Loader2 className="w-4 h-4 animate-spin" />
                      <span>AI is enhancing this section...</span>
                    </motion.div>
                  )}
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Summary */}
      {overallProgress === 100 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="mt-6 p-4 bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg"
        >
          <div className="flex items-center space-x-3">
            <CheckCircle className="w-6 h-6 text-green-500" />
            <div>
              <h4 className="font-semibold text-green-800">Processing Complete!</h4>
              <p className="text-sm text-green-700">
                All sections have been enhanced with AI-generated content. Your document is ready for download.
              </p>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
}