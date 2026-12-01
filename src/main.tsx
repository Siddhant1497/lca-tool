import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import { LCAProvider } from './context/LCAContext';
import { HubProvider } from './context/HubContext';
import { UiProvider, initialTheme } from './context/UiContext';
import { ToastProvider } from './components/ui/Toast';
import { CloudProvider } from './context/CloudContext';
import './index.css';
import './utils/install';

document.documentElement.dataset.theme = initialTheme(); // before first paint → no theme flash

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <UiProvider>
      <LCAProvider>
        <HubProvider>
          <ToastProvider>
            <CloudProvider>
              <App />
            </CloudProvider>
          </ToastProvider>
        </HubProvider>
      </LCAProvider>
    </UiProvider>
  </React.StrictMode>,
);

// Offline + installable: register the service worker in production builds served over http(s).
if ((import.meta as unknown as { env: { PROD: boolean } }).env.PROD && 'serviceWorker' in navigator && location.protocol.startsWith('http')) {
  // Not tied to window 'load': a slow web-font server can hold that event back for a long time.
  setTimeout(() => { navigator.serviceWorker.register('./sw.js').catch(() => { /* offline support is optional */ }); }, 1500);
}
