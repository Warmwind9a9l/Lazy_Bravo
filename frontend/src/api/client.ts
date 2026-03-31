import axios from 'axios';
import type { AxiosInstance } from 'axios';
import { useToast } from 'vue-toastification';

const client: AxiosInstance = axios.create({
  baseURL: 'http://localhost:5001',
  timeout: 30000, // 默认 30 秒
});

// 长时间操作的客户端（2 分钟超时）
export const longTimeoutClient: AxiosInstance = axios.create({
  baseURL: 'http://localhost:5001',
  timeout: 120000, // 2 分钟
});

export const handleApiError = (error: unknown): never => {
  console.error('API调用失败:', error);
  const toast = useToast();

  let message = '网络错误，请稍后重试';
  if (axios.isAxiosError(error)) {
    message = error.response?.data?.message || error.message || message;
  } else if (error instanceof Error) {
    message = error.message;
  }

  toast.error(message);
  throw error;
};

export default client;