import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './styles/index.css';
import { StayGuardApp } from './StayGuardApp';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <StayGuardApp />
  </StrictMode>
);
