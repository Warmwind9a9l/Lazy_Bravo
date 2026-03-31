import { ref, onUnmounted } from 'vue';

export function useAutoSave(
  saveFunction: () => Promise<void>,
  delay: number = 1000
) {
  const saveTimeout = ref<number | null>(null);
  const isSaving = ref(false);
  const saveStatusVisible = ref(false);

  const triggerSave = () => {
    if (saveTimeout.value) {
      clearTimeout(saveTimeout.value);
    }
    saveTimeout.value = window.setTimeout(async () => {
      isSaving.value = true;
      try {
        await saveFunction();
        saveStatusVisible.value = true;
        setTimeout(() => {
          saveStatusVisible.value = false;
        }, 2000);
      } finally {
        isSaving.value = false;
      }
    }, delay);
  };

  const forceSave = async () => {
    if (saveTimeout.value) {
      clearTimeout(saveTimeout.value);
    }
    isSaving.value = true;
    try {
      await saveFunction();
    } finally {
      isSaving.value = false;
    }
  };

  onUnmounted(() => {
    if (saveTimeout.value) {
      clearTimeout(saveTimeout.value);
    }
  });

  return {
    triggerSave,
    forceSave,
    isSaving,
    saveStatusVisible
  };
}