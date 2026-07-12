import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { QueueProvider } from './context/QueueContext';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { ProtectedRoute } from './components/ProtectedRoute';

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <QueueProvider>
        <BrowserRouter>
          <Routes>
            {/* Doctor authentication page */}
            <Route path="/login" element={<Login />} />

            {/* Protected dashboard access */}
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              }
            />

            {/* Default Route redirects to Dashboard (which checks auth) */}
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            
            {/* Fallback wildcard path redirects to Dashboard */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </BrowserRouter>
      </QueueProvider>
    </ThemeProvider>
  );
};

export default App;
