import { 
  TemplateMeta, 
  ChatMessage, 
  ChatSession, 
  DocumentPreview,
  ApiResponse,
  GenerateDocumentRequest,
  ChatRequest,
  ChatResponse,
  DocumentType,
  DocumentSection,
  EnhancedDocumentRequest,
  EnhancedProcessingResult,
  ProcessingStatus
} from './types';
import { BASE_URL, API_ENDPOINTS } from './constants';

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = BASE_URL) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    try {
      console.log(`Making API request to: ${this.baseUrl}${endpoint}`, options);
      
      const response = await fetch(`${this.baseUrl}${endpoint}`, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      console.log(`Response status: ${response.status}`, response.statusText);

      if (!response.ok) {
        const errorText = await response.text();
        console.error(`API request failed: ${response.status} - ${errorText}`);
        throw new Error(`HTTP ${response.status}: ${errorText}`);
      }

      const data = await response.json();
      console.log(`API response data:`, data);
      return { success: true, data };
    } catch (error) {
      console.error('API request failed:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
      };
    }
  }

  // Template Management
  async fetchTemplates(): Promise<TemplateMeta[]> {
    const response = await this.request<TemplateMeta[]>(API_ENDPOINTS.TEMPLATES);
    if (!response.success) {
      throw new Error(response.error || 'Failed to fetch templates');
    }
    return response.data || [];
  }

  // Document Generation
  async generateDocument(request: GenerateDocumentRequest): Promise<Blob> {
    const response = await fetch(`${this.baseUrl}${API_ENDPOINTS.GENERATE_DOCUMENT}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`Failed to generate document: ${response.statusText}`);
    }

    return response.blob();
  }

  // Chat Session Management
  async startChatSession(templateId: string): Promise<ChatSession> {
    const response = await this.request<{ session_id: string; assistant: string }>(
      API_ENDPOINTS.CHAT_START,
      {
        method: 'POST',
        body: JSON.stringify({ template_id: templateId }),
      }
    );

    if (!response.success) {
      throw new Error(response.error || 'Failed to start chat session');
    }

    const data = response.data!;
    return {
      id: data.session_id,
      templateId,
      messages: [
        {
          id: '1',
          sender: 'assistant',
          text: data.assistant,
          timestamp: new Date(),
        },
      ],
      isComplete: false,
    };
  }

  async sendChatMessage(request: ChatRequest): Promise<ChatResponse> {
    const response = await this.request<ChatResponse>(
      API_ENDPOINTS.CHAT_NEXT,
      {
        method: 'POST',
        body: JSON.stringify(request),
      }
    );

    if (!response.success) {
      throw new Error(response.error || 'Failed to send chat message');
    }

    return response.data!;
  }

  // ChatGPT Integration
  async chatWithGPT(message: string, context?: string): Promise<string> {
    const response = await this.request<{ response: string }>(
      API_ENDPOINTS.CHAT_GPT,
      {
        method: 'POST',
        body: JSON.stringify({ message, context }),
      }
    );

    if (!response.success) {
      throw new Error(response.error || 'Failed to get ChatGPT response');
    }

    return response.data!.response;
  }

  // Document Preview
  async getDocumentPreview(documentId: string): Promise<DocumentPreview> {
    const response = await this.request<DocumentPreview>(
      `${API_ENDPOINTS.PREVIEW}/${documentId}`
    );

    if (!response.success) {
      throw new Error(response.error || 'Failed to get document preview');
    }

    return response.data!;
  }

  // File Download
  async downloadDocument(filename: string): Promise<Blob> {
    const response = await fetch(`${this.baseUrl}${API_ENDPOINTS.DOWNLOAD}/${filename}`);

    if (!response.ok) {
      throw new Error(`Failed to download document: ${response.statusText}`);
    }

    return response.blob();
  }

  // Template Upload
  async uploadTemplate(file: File): Promise<TemplateMeta> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${this.baseUrl}${API_ENDPOINTS.UPLOAD_TEMPLATE}`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Failed to upload template: ${response.statusText}`);
    }

    return response.json();
  }

  // Enhanced Document Processing Methods
  async getDocumentTypes(): Promise<ApiResponse<DocumentType[]>> {
    // For now, return services agreement. Later can be expanded
    const documentTypes: DocumentType[] = [
      {
        id: 'services-agreement',
        name: 'Services Agreement',
        description: 'Professional services agreement with AI-enhanced content generation',
        icon: 'FileText',
        requiredFields: [
          'clientInfo.name',
          'clientInfo.address', 
          'clientInfo.contactPerson',
          'clientInfo.email',
          'clientInfo.phone',
          'serviceDetails.description',
          'serviceDetails.scope',
          'serviceDetails.deliverables',
          'serviceDetails.timeline',
          'terms.paymentTerms',
          'terms.duration',
          'terms.terminationClause',
          'terms.governingLaw'
        ]
      }
    ];
    return { success: true, data: documentTypes };
  }

  async analyzeTemplate(file: File): Promise<ApiResponse<{ sections: DocumentSection[]; summary: any }>> {
    const formData = new FormData();
    formData.append('file', file);

    // Use special request method for file uploads
    const response = await fetch(`${this.baseUrl}/documents/analyze`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      return {
        success: false,
        error: `HTTP ${response.status}: ${errorText}`,
      };
    }

    const data = await response.json();
    return { success: true, data };
  }

  async processEnhancedDocument(request: EnhancedDocumentRequest): Promise<ApiResponse<EnhancedProcessingResult>> {
    // Convert camelCase to snake_case for backend compatibility
    const backendRequest = {
      client_info: {
        name: request.clientInfo.name,
        address: request.clientInfo.address,
        contact_person: request.clientInfo.contactPerson,
        email: request.clientInfo.email,
        phone: request.clientInfo.phone
      },
      service_details: {
        description: request.serviceDetails.description,
        scope: request.serviceDetails.scope,
        deliverables: request.serviceDetails.deliverables,
        timeline: request.serviceDetails.timeline
      },
      terms: {
        payment_terms: request.terms.paymentTerms,
        duration: request.terms.duration,
        termination_clause: request.terms.terminationClause,
        governing_law: request.terms.governingLaw
      },
      generate_pdf: request.generatePdf,
      use_s3_template: request.useS3Template
    };

    if (request.templateId) backendRequest.template_id = request.templateId;
    if (request.templatePath) backendRequest.template_path = request.templatePath;

    return this.request<EnhancedProcessingResult>('/documents/services-agreement', {
      method: 'POST',
      body: JSON.stringify(backendRequest),
    });
  }

  async getProcessingStatus(processingId: string): Promise<ApiResponse<ProcessingStatus>> {
    return this.request<ProcessingStatus>(`/processing/${processingId}/status`);
  }

  async downloadProcessedDocument(processingId: string, fileType: 'docx' | 'pdf' | 'report'): Promise<Blob> {
    const response = await fetch(`${this.baseUrl}/documents/${processingId}/download/${fileType}`);
    if (!response.ok) {
      throw new Error(`Download failed: ${response.statusText}`);
    }
    return response.blob();
  }

  async enhanceContent(content: string, sectionType: string, instructions?: string): Promise<ApiResponse<{ enhancedContent: string }>> {
    return this.request<{ enhancedContent: string }>('/content/enhance', {
      method: 'POST',
      body: JSON.stringify({
        content,
        sectionType,
        enhancementInstructions: instructions
      }),
    });
  }

  async uploadEnhancedTemplate(file: File, templateName?: string, metadata?: Record<string, string>): Promise<ApiResponse<{ templateId: string; message: string }>> {
    const formData = new FormData();
    formData.append('file', file);
    if (templateName) formData.append('template_name', templateName);
    if (metadata) formData.append('metadata', JSON.stringify(metadata));

    const response = await fetch(`${this.baseUrl}/templates/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      return {
        success: false,
        error: `HTTP ${response.status}: ${errorText}`,
      };
    }

    const data = await response.json();
    return { success: true, data };
  }

  async listEnhancedTemplates(): Promise<ApiResponse<{ templates: any[]; total: number }>> {
    return this.request<{ templates: any[]; total: number }>('/templates');
  }

  async deleteTemplate(templateId: string): Promise<ApiResponse<{ message: string }>> {
    return this.request<{ message: string }>(`/templates/${templateId}`, {
      method: 'DELETE',
    });
  }
}

export const apiClient = new ApiClient();

// Legacy functions for backward compatibility
export const fetchTemplates = () => apiClient.fetchTemplates();
export const generateDocument = (templateId: string, answers: Record<string, string>) =>
  apiClient.generateDocument({ templateId, answers });
export const chatStart = (templateId: string) => apiClient.startChatSession(templateId);
export const chatNext = (sessionId: string, message: string) =>
  apiClient.sendChatMessage({ sessionId, message }); 