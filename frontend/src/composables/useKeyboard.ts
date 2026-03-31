import { onMounted, onUnmounted } from 'vue';

/**
 * 快捷键组合式函数
 * @example
 * const { onKey } = useKeyboard();
 * onKey('ctrl+s', () => save());
 * onKey('escape', () => close());
 */
export function useKeyboard() {
  const handlers = new Map<string, (e: KeyboardEvent) => void>();

  const parseKey = (key: string) => {
    const parts = key.toLowerCase().split('+');
    const mainKey = parts.pop()!;
    return {
      ctrl: parts.includes('ctrl'),
      shift: parts.includes('shift'),
      alt: parts.includes('alt'),
      key: mainKey
    };
  };

  const onKey = (keyCombo: string, callback: () => void) => {
    const parsed = parseKey(keyCombo);

    const handler = (e: KeyboardEvent) => {
      const match =
        e.ctrlKey === parsed.ctrl &&
        e.shiftKey === parsed.shift &&
        e.altKey === parsed.alt &&
        e.key.toLowerCase() === parsed.key;

      if (match) {
        e.preventDefault();
        callback();
      }
    };

    handlers.set(keyCombo, handler);
  };

  const handleKeyDown = (e: KeyboardEvent) => {
    handlers.forEach((handler) => handler(e));
  };

  onMounted(() => {
    window.addEventListener('keydown', handleKeyDown);
  });

  onUnmounted(() => {
    window.removeEventListener('keydown', handleKeyDown);
    handlers.clear();
  });

  return { onKey };
}