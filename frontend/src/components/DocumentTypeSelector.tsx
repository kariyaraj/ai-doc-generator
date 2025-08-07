import React from 'react';
import { motion } from 'framer-motion';
import { FileText, CheckCircle } from 'lucide-react';
import { DocumentType } from '../types';

interface DocumentTypeSelectorProps {
  documentTypes: DocumentType[];
  selectedType: DocumentType | null;
  onSelect: (type: DocumentType) => void;
  disabled?: boolean;
}

export default function DocumentTypeSelector({
  documentTypes,
  selectedType,
  onSelect,
  disabled = false
}: DocumentTypeSelectorProps) {
  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900">Select Document Type</h3>
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {documentTypes.map((type, index) => {
          const isSelected = selectedType?.id === type.id;
          
          return (
            <motion.div
              key={type.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
              whileHover={{ scale: disabled ? 1 : 1.02 }}
              whileTap={{ scale: disabled ? 1 : 0.98 }}
            >
              <button
                onClick={() => !disabled && onSelect(type)}
                disabled={disabled}
                className={`
                  w-full p-6 rounded-xl border-2 text-left transition-all duration-200
                  ${isSelected 
                    ? 'border-blue-500 bg-blue-50 shadow-md' 
                    : 'border-gray-200 bg-white hover:border-blue-300 hover:shadow-sm'
                  }
                  ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
                `}
              >
                <div className="flex items-start justify-between mb-3">
                  <div className={`
                    p-3 rounded-lg
                    ${isSelected ? 'bg-blue-500' : 'bg-gray-100'}
                  `}>
                    <FileText className={`w-6 h-6 ${isSelected ? 'text-white' : 'text-gray-600'}`} />
                  </div>
                  
                  {isSelected && (
                    <motion.div
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      transition={{ duration: 0.2 }}
                    >
                      <CheckCircle className="w-6 h-6 text-blue-500" />
                    </motion.div>
                  )}
                </div>
                
                <h4 className={`
                  font-semibold mb-2
                  ${isSelected ? 'text-blue-900' : 'text-gray-900'}
                `}>
                  {type.name}
                </h4>
                
                <p className={`
                  text-sm leading-relaxed
                  ${isSelected ? 'text-blue-700' : 'text-gray-600'}
                `}>
                  {type.description}
                </p>
                
                <div className="mt-4 flex flex-wrap gap-2">
                  {type.requiredFields.slice(0, 3).map((field, idx) => (
                    <span
                      key={idx}
                      className={`
                        px-2 py-1 rounded-full text-xs font-medium
                        ${isSelected 
                          ? 'bg-blue-100 text-blue-700' 
                          : 'bg-gray-100 text-gray-600'
                        }
                      `}
                    >
                      {field.split('.').pop()?.replace(/([A-Z])/g, ' $1').trim()}
                    </span>
                  ))}
                  {type.requiredFields.length > 3 && (
                    <span className={`
                      px-2 py-1 rounded-full text-xs font-medium
                      ${isSelected 
                        ? 'bg-blue-100 text-blue-700' 
                        : 'bg-gray-100 text-gray-600'
                      }
                    `}>
                      +{type.requiredFields.length - 3} more
                    </span>
                  )}
                </div>
              </button>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}