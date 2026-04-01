import client, { longTimeoutClient, handleApiError } from './client';
import type { ApiResponse, TaskProgress, TtsStatusResponse } from '@/types';

export const autoApi = {
  /** 查询 TTS 任务状态 */
  async getTtsStatus(projectId: string): Promise<TtsStatusResponse> {
    try {
      const response = await client.get<TtsStatusResponse>(`/api/tts_status/${projectId}`);
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 启动封面生成任务 */
  async startGenerateCover(projectId: string): Promise<{ task_id: string }> {
    try {
      const response = await client.post<{ task_id: string }>('/api/start_generate_cover', {
        project_id: projectId
      });
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 启动配音生成任务 */
  async startGenerateTTS(projectId: string): Promise<{ task_id: string }> {
    try {
      const response = await client.post<{ task_id: string }>('/api/start_generate_tts', {
        project_id: projectId
      });
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 查询任务进度 */
  async getTaskProgress(taskId: string): Promise<TaskProgress> {
    try {
      const response = await client.get<TaskProgress>('/api/task_progress', {
        params: { task_id: taskId }
      });
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 直接生成封面（同步方式，备用） */
  async generateCover(projectId: string): Promise<ApiResponse> {
    try {
      const response = await longTimeoutClient.post<ApiResponse>('/api/generate_cover', {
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

  /** 直接生成配音（同步方式，备用） */
  async generateTTS(projectId: string): Promise<ApiResponse> {
    try {
      const response = await longTimeoutClient.post<ApiResponse>('/api/generate_tts', {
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