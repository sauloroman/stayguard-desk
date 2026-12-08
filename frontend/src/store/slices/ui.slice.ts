import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

export interface UiState {
  activeModal: string | null;
  modalData: unknown;
}

interface OpenModalPayload {
  key: string;
  data?: unknown;
}

const initialState: UiState = {
  activeModal: null,
  modalData: null,
};

export const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    onOpenModal: (state, { payload }: PayloadAction<OpenModalPayload>) => {
      state.activeModal = payload.key;
      state.modalData = payload.data ?? null;
    },
    onCloseModal: (state) => {
      state.activeModal = null;
      state.modalData = null;
    },
  },
});

export const { onOpenModal, onCloseModal } = uiSlice.actions;
