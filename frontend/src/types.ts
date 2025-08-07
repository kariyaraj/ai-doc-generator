export interface TemplateMeta {
  id: string;
  name: string;
  description: string;
  questions: string[];
  category: string;
  icon: string;
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  timestamp: Date;
  isLoading?: boolean;
}

export interface ChatSession {
  id: string;
  templateId: string;
  messages: ChatMessage[];
  isComplete: boolean;
  downloadUrl?: string;
}

export interface DocumentPreview {
  id: string;
  name: string;
  content: string;
  downloadUrl: string;
  createdAt: Date;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}

export interface GenerateDocumentRequest {
  templateId: string;
  answers: Record<string, string>;
  useChatGPT?: boolean;
}

export interface ChatRequest {
  sessionId: string;
  message: string;
}

export interface ChatResponse {
  sessionId: string;
  assistant: string;
  done: boolean;
  downloadUrl?: string;
  preview?: DocumentPreview;
}

// Enhanced Document Processing Types
export interface DocumentType {
  id: string;
  name: string;
  description: string;
  icon: string;
  requiredFields: string[];
}

export interface DocumentSection {
  type: string;
  title: string;
  content: string;
  startParagraph: number;
  endParagraph: number;
  subsections?: DocumentSection[];
}

export interface ProcessingStatus {
  processingId: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  currentSection?: string;
  progress: number;
  sectionsProcessed: number;
  totalSections: number;
}

export interface EnhancedDocumentRequest {
  templateId?: string;
  templatePath?: string;
  clientInfo: {
    name: string;
    address: string;
    contactPerson: string;
    email: string;
    phone: string;
  };
  serviceDetails: {
    description: string;
    scope: string;
    deliverables: string;
    timeline: string;
  };
  terms: {
    paymentTerms: string;
    duration: string;
    terminationClause: string;
    governingLaw: string;
  };
  generatePdf: boolean;
  useS3Template: boolean;
}

export interface EnhancedProcessingResult {
  processingId: string;
  status: string;
  summary: {
    sectionsIdentified: number;
    sectionsProcessed: number;
    validationScore: string;
  };
  outputFiles: {
    docx?: string;
    pdf?: string;
    report?: string;
  };
  validationResults: {
    overallScore: string;
    recommendations: string[];
    criticalIssues: string[];
  };
  documentSummary: string;
}

export interface ChatContext {
  documentType: string;
  currentField: string;
  collectedData: Record<string, any>;
  remainingFields: string[];
} 