/**
 * useKeyboardShortcuts Hook
 * Provides keyboard shortcuts for power users
 */
import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

export const useKeyboardShortcuts = () => {
  const navigate = useNavigate();
  
  useEffect(() => {
    const handleKeyDown = (e) => {
      // Don't trigger if typing in input/textarea
      if (['INPUT', 'TEXTAREA'].includes(e.target.tagName)) {
        return;
      }
      
      const isMac = navigator.platform.toUpperCase().indexOf('MAC') >= 0;
      const modifier = isMac ? e.metaKey : e.ctrlKey;
      
      // Cmd/Ctrl + K: Command palette (already implemented in App.jsx)
      if (modifier && e.key === 'k') {
        e.preventDefault();
        window.dispatchEvent(new CustomEvent('openCommandPalette'));
        return;
      }
      
      // Cmd/Ctrl + /: Help/Shortcuts
      if (modifier && e.key === '/') {
        e.preventDefault();
        window.dispatchEvent(new CustomEvent('openKeyboardShortcuts'));
        return;
      }
      
      // G + D: Go to Dashboard
      if (e.key === 'g' && !modifier) {
        const timer = setTimeout(() => {
          // Check if 'd' was pressed within 500ms
          const checkD = (e2) => {
            if (e2.key === 'd' && !modifier) {
              navigate('/dashboard');
              window.removeEventListener('keydown', checkD);
            }
          };
          window.addEventListener('keydown', checkD);
          setTimeout(() => {
            window.removeEventListener('keydown', checkD);
          }, 500);
        }, 0);
        
        return () => clearTimeout(timer);
      }
      
      // G + C: Go to Chatbot
      if (e.key === 'g' && !modifier) {
        const timer = setTimeout(() => {
          const checkC = (e2) => {
            if (e2.key === 'c' && !modifier) {
              navigate('/chatbot');
              window.removeEventListener('keydown', checkC);
            }
          };
          window.addEventListener('keydown', checkC);
          setTimeout(() => {
            window.removeEventListener('keydown', checkC);
          }, 500);
        }, 0);
      }
      
      // G + A: Go to Analysis
      if (e.key === 'g' && !modifier) {
        const timer = setTimeout(() => {
          const checkA = (e2) => {
            if (e2.key === 'a' && !modifier) {
              navigate('/analysis');
              window.removeEventListener('keydown', checkA);
            }
          };
          window.addEventListener('keydown', checkA);
          setTimeout(() => {
            window.removeEventListener('keydown', checkA);
          }, 500);
        }, 0);
      }
      
      // Escape: Close modals/dropdowns
      if (e.key === 'Escape') {
        window.dispatchEvent(new CustomEvent('closeModals'));
      }
    };
    
    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [navigate]);
};

export default useKeyboardShortcuts;
