/**
 * 轮询进度 Hook
 * 用于长时间操作的进度查询
 */
import { ref, readonly } from 'vue';
import { autoApi } from '@/api';
import type { TaskProgress, TaskStatus } from '@/types';

export interface PollingOptions {
  /** 轮询间隔（毫秒），默认 1000 */
  interval?: number;
  /** 最大轮询次数，默认 120（2分钟） */
  maxAttempts?: number;
  /** 进度更新回调 */
  onProgress?: (progress: number, message: string) => void;
  /** 完成回调 */
  onComplete?: (result: TaskProgress['result']) => void;
  /** 失败回调 */
  onError?: (message: string) => void;
}

export function usePolling() {
  const isPolling = ref(false);
  const progress = ref(0);
  const message = ref('');
  const status = ref<TaskStatus>('pending');

  /**
   * 启动轮询
   * @param startFn 启动任务的函数，返回 task_id
   * @param options 轮询配置
   */
  const startPolling = async (
    startFn: () => Promise<{ task_id: string }>,
    options: PollingOptions = {}
  ): Promise<boolean> => {
    const {
      interval = 1000,
      maxAttempts = 120,
      onProgress,
      onComplete,
      onError
    } = options;

    isPolling.value = true;
    progress.value = 0;
    message.value = '启动任务...';
    status.value = 'pending';

    try {
      // 启动任务
      const { task_id } = await startFn();
      let attempts = 0;

      // 开始轮询
      while (attempts < maxAttempts) {
        attempts++;
        await new Promise(resolve => setTimeout(resolve, interval));

        const taskProgress = await autoApi.getTaskProgress(task_id);
        progress.value = taskProgress.progress;
        message.value = taskProgress.message;
        status.value = taskProgress.status;

        onProgress?.(taskProgress.progress, taskProgress.message);

        if (taskProgress.status === 'completed') {
          isPolling.value = false;
          onComplete?.(taskProgress.result);
          return taskProgress.result?.success ?? true;
        }

        if (taskProgress.status === 'failed') {
          isPolling.value = false;
          onError?.(taskProgress.message);
          return false;
        }
      }

      // 超时
      isPolling.value = false;
      onError?.('任务超时');
      return false;
    } catch (error) {
      isPolling.value = false;
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      onError?.(errorMsg);
      return false;
    }
  };

  /**
   * 模拟进度（后端不支持时使用）
   * 基于时间估算进度
   */
  const simulateProgress = async (
    action: () => Promise<boolean>,
    title: string,
    options: PollingOptions = {}
  ): Promise<boolean> => {
    const {
      interval = 500,
      maxAttempts = 240, // 2 分钟
      onProgress,
      onComplete,
      onError
    } = options;

    isPolling.value = true;
    progress.value = 0;
    message.value = `${title}准备中...`;
    status.value = 'processing';

    let attempts = 0;
    const actionPromise = action();

    // 模拟进度动画
    const progressInterval = setInterval(() => {
      if (attempts < maxAttempts) {
        attempts++;
        // 进度在 90% 以内平滑增长，最后 10% 等待实际完成
        const targetProgress = Math.min(90, (attempts / maxAttempts) * 100);
        progress.value = targetProgress;
        message.value = `${title}进行中... ${Math.round(targetProgress)}%`;
        onProgress?.(targetProgress, message.value);
      }
    }, interval);

    try {
      const result = await actionPromise;
      clearInterval(progressInterval);

      progress.value = 100;
      message.value = result ? `${title}完成` : `${title}失败`;
      status.value = result ? 'completed' : 'failed';
      isPolling.value = false;

      if (result) {
        onComplete?.({ success: true });
      } else {
        onError?.(`${title}失败`);
      }

      return result;
    } catch (error) {
      clearInterval(progressInterval);
      isPolling.value = false;
      status.value = 'failed';
      const errorMsg = error instanceof Error ? error.message : '未知错误';
      onError?.(errorMsg);
      return false;
    }
  };

  return {
    isPolling: readonly(isPolling),
    progress: readonly(progress),
    message: readonly(message),
    status: readonly(status),
    startPolling,
    simulateProgress
  };
}