import client, { longTimeoutClient, handleApiError } from './client';

interface DifyGenerateResponse {
  status: string;
  content: string;
  douyin_title: string;
  douyin_tags: string;
  file_saved: boolean;
  message?: string;
}

export const difyApi = {
  /** 生成文案（通过 project_id 自动获取信息） */
  async generateByProject(projectId: string, saveToFile = true): Promise<DifyGenerateResponse> {
    try {
      const response = await longTimeoutClient.post<DifyGenerateResponse>('/api/dify/generate', {
        project_id: projectId,
        save_to_file: saveToFile
      });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '生成失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 生成文案（直接传入参数） */
  async generateDirect(mainTitle: string, subTitle?: string, tags?: string[]): Promise<DifyGenerateResponse> {
    try {
      const response = await longTimeoutClient.post<DifyGenerateResponse>('/api/dify/generate', {
        main_title: mainTitle,
        sub_title: subTitle || '',
        tags: tags
      });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '生成失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 检查 Dify 配置状态 */
  async getStatus(): Promise<{ status: string; configured: boolean; base_url?: string }> {
    try {
      const response = await client.get('/api/dify/status');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  }
};