export const BASE_URL = 'http://localhost:8000';

export const API_ENDPOINTS = {
  TEMPLATES: '/templates',
  GENERATE_DOCUMENT: '/generate-from-template',
  CHAT_START: '/chat/start',
  CHAT_NEXT: '/chat/next',
  CHAT_GPT: '/chat/gpt',
  DOWNLOAD: '/download',
  PREVIEW: '/preview',
  UPLOAD_TEMPLATE: '/upload-template',
} as const;

export const TEMPLATE_CATEGORIES = {
  AGREEMENTS: 'agreements',
  CONTRACTS: 'contracts',
  LEGAL_FORMS: 'legal_forms',
  BUSINESS: 'business',
} as const;

export const CHAT_MODES = {
  GUIDED: 'guided',
  FREEFORM: 'freeform',
  HYBRID: 'hybrid',
} as const;

export const DOCUMENT_STATUS = {
  DRAFT: 'draft',
  GENERATING: 'generating',
  COMPLETE: 'complete',
  ERROR: 'error',
} as const; 