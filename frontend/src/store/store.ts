import { configureStore } from '@reduxjs/toolkit';
import { analyticsSlice } from './slices/analytics.slice';
import { predictionsSlice } from './slices/predictions.slice';
import { uiSlice } from './slices/ui.slice';

export const store = configureStore({
  reducer: {
    ui: uiSlice.reducer,
    predictions: predictionsSlice.reducer,
    analytics: analyticsSlice.reducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
