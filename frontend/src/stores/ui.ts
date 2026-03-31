import { defineStore } from 'pinia';

interface ConfirmDialogState {
  visible: boolean;
  title: string;
  message: string;
  onConfirm: (() => void) | null;
  onCancel: (() => void) | null;
}

export const useUIStore = defineStore('ui', {
  state: () => ({
    confirmDialog: {
      visible: false,
      title: '',
      message: '',
      onConfirm: null,
      onCancel: null
    } as ConfirmDialogState
  }),

  actions: {
    showConfirm(title: string, message: string, onConfirm: () => void, onCancel?: () => void) {
      this.confirmDialog = {
        visible: true,
        title,
        message,
        onConfirm,
        onCancel: onCancel || null
      };
    },

    hideConfirm() {
      this.confirmDialog.visible = false;
      this.confirmDialog.onConfirm = null;
      this.confirmDialog.onCancel = null;
    },

    confirm() {
      if (this.confirmDialog.onConfirm) {
        this.confirmDialog.onConfirm();
      }
      this.hideConfirm();
    },

    cancel() {
      if (this.confirmDialog.onCancel) {
        this.confirmDialog.onCancel();
      }
      this.hideConfirm();
    }
  }
});