import client, { handleApiError } from './client';
import type { Tag, ApiResponse } from '@/types';

export const tagApi = {
  /** 获取所有标签 */
  getAllTags: async (): Promise<Tag[]> => {
    try {
      const response = await client.get<Tag[]>('/api/tags');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 创建标签 */
  createTag: async (name: string): Promise<ApiResponse> => {
    try {
      const response = await client.post<ApiResponse>('/api/tags', { name });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '创建标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 删除标签 */
  deleteTag: async (id: number): Promise<ApiResponse> => {
    try {
      const response = await client.delete<ApiResponse>(`/api/tags/${id}`);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '删除标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 为项目添加标签 */
  addTagToProject: async (projectId: string, tagId: number): Promise<ApiResponse> => {
    try {
      const response = await client.post<ApiResponse>(`/api/project/${projectId}/add_tag`, { tag_id: tagId });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '添加标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 从项目移除标签 */
  removeTagFromProject: async (projectId: string, tagId: number): Promise<ApiResponse> => {
    try {
      const response = await client.post<ApiResponse>(`/api/project/${projectId}/remove_tag`, { tag_id: tagId });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '移除标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};