import client, { handleApiError } from './client';
import type { SaveFileData, FileContentResponse, ApiResponse } from '@/types';

/** 获取音频文件 URL */
export const getAudioUrl = (projectId: string): string => {
  return `${client.defaults.baseURL}/media/${projectId}/get_audio`;
};

export const fileApi = {
  /** 获取文件内容 */
  getFileContent: async (projectId: string, filename: string): Promise<FileContentResponse> => {
    try {
      const response = await client.get<FileContentResponse>(
        `/api/get_file_content?project_id=${projectId}&filename=${encodeURIComponent(filename)}`
      );
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '读取文件失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 保存文件内容 */
  saveFileContent: async (data: SaveFileData): Promise<ApiResponse> => {
    try {
      const response = await client.post<ApiResponse>('/api/save_content', data);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '保存文件失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};