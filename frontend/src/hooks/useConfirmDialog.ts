import { useCallback, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { onCloseModal, onOpenModal } from '../store/slices/ui.slice';
import type { AppDispatch, RootState } from '../store/store';

export const useConfirmDialog = <T,>(confirmKey: string) => {
  const dispatch = useDispatch<AppDispatch>();
  const { activeModal, modalData } = useSelector((state: RootState) => state.ui);

  const [isConfirming, setIsConfirming] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const isOpen = activeModal === confirmKey;
  const target = isOpen ? (modalData as T | null) : null;

  const requestConfirm = useCallback(
    (item: T) => {
      setErrorMessage(null);
      dispatch(onOpenModal({ key: confirmKey, data: item }));
    },
    [dispatch, confirmKey]
  );

  const cancel = useCallback(() => {
    if (isConfirming) return;
    setErrorMessage(null);
    dispatch(onCloseModal());
  }, [dispatch, isConfirming]);

  const confirm = useCallback(
    async (onConfirmAction: (item: T) => Promise<void>) => {
      if (!target) return;

      setIsConfirming(true);
      setErrorMessage(null);

      try {
        await onConfirmAction(target);
        dispatch(onCloseModal());
      } catch (error) {
        const message =
          error instanceof Error ? error.message : 'No se pudo completar la acción.';
        setErrorMessage(message);
      } finally {
        setIsConfirming(false);
      }
    },
    [dispatch, target]
  );

  return {
    isOpen,
    target,
    isConfirming,
    errorMessage,
    requestConfirm,
    cancel,
    confirm,
  };
};
