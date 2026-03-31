import client, { handleApiError } from './client';
import type { UpdateTaskData, UpdateTaskResponse } from '@/types';

export const taskApi = {
  /** 更新任务状态 */
  updateTask: async (data: UpdateTaskData): Promise<UpdateTaskResponse> => {
    try {
      const response = await client.post<UpdateTaskResponse>('/api/tasks/update', data);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '更新任务失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};