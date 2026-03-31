import client, { handleApiError } from './client';
import type { ApiResponse } from '@/types';

export const autoApi = {
  generateCover: async (projectId: string): Promise<ApiResponse> => {
    try {
      const response = await client.post<ApiResponse>('/api/generate_cover', {
        project_id: projectId
      });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '生成封面失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  generateTTS: async (projectId: string): Promise<ApiResponse> => {
    try {
      const response = await client.post<ApiResponse>('/api/generate_tts', {
        project_id: projectId
      });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '生成配音失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};