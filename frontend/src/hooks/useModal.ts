import { useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { onCloseModal, onOpenModal } from '../store/slices/ui.slice';
import type { AppDispatch, RootState } from '../store/store';

export const useModal = <T = undefined>(modalKey: string) => {
  const dispatch = useDispatch<AppDispatch>();
  const { activeModal, modalData } = useSelector((state: RootState) => state.ui);

  const isOpen = activeModal === modalKey;
  const selectedItem = isOpen ? (modalData as T | null) : null;

  const open = useCallback(
    (item?: T) => {
      dispatch(onOpenModal({ key: modalKey, data: item ?? null }));
    },
    [dispatch, modalKey]
  );

  const close = useCallback(() => {
    dispatch(onCloseModal());
  }, [dispatch]);

  return {
    isOpen,
    selectedItem,
    open,
    close,
  };
};
