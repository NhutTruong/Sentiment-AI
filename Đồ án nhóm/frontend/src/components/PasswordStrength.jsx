/**
 * Password Strength Indicator Component
 * Shows visual feedback for password strength
 */
import { useMemo } from 'react';

export default function PasswordStrength({ password }) {
  const strength = useMemo(() => {
    if (!password) return 0;
    
    let score = 0;
    
    // Length scoring (max 40 points)
    if (password.length >= 8) score += 20;
    if (password.length >= 12) score += 10;
    if (password.length >= 16) score += 10;
    
    // Character variety (max 40 points)
    if (/[a-z]/.test(password)) score += 10;
    if (/[A-Z]/.test(password)) score += 10;
    if (/\d/.test(password)) score += 10;
    if (/[!@#$%^&*(),.?":{}|<>\[\]\\\/_+\-=~`]/.test(password)) score += 10;
    
    // Bonus for length (max 20 points)
    if (password.length >= 20) score += 20;
    
    return Math.min(score, 100);
  }, [password]);
  
  const getStrengthInfo = () => {
    if (strength < 30) {
      return { 
        label: 'Yếu', 
        color: '#E03131',
        bgColor: '#ffe3e3',
        suggestions: ['Thêm chữ hoa', 'Thêm số', 'Thêm ký tự đặc biệt', 'Tăng độ dài']
      };
    }
    if (strength < 60) {
      return { 
        label: 'Trung bình', 
        color: '#F59F00',
        bgColor: '#fff4e6',
        suggestions: ['Thêm ký tự đặc biệt', 'Tăng độ dài lên 12+ ký tự']
      };
    }
    if (strength < 80) {
      return { 
        label: 'Mạnh', 
        color: '#51CF66',
        bgColor: '#d3f9d8',
        suggestions: []
      };
    }
    return { 
      label: 'Rất mạnh', 
      color: '#2F9E44',
      bgColor: '#b2f2bb',
      suggestions: []
    };
  };
  
  const { label, color, bgColor, suggestions } = getStrengthInfo();
  
  if (!password) return null;
  
  return (
    <div className="password-strength" style={{ marginTop: '8px' }}>
      <div className="strength-bar-container" style={{
        width: '100%',
        height: '4px',
        backgroundColor: '#e9ecef',
        borderRadius: '2px',
        overflow: 'hidden',
        marginBottom: '8px'
      }}>
        <div
          className="strength-fill"
          style={{
            width: `${strength}%`,
            height: '100%',
            backgroundColor: color,
            borderRadius: '2px',
            transition: 'all 0.3s ease'
          }}
        />
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span style={{ 
          color, 
          fontSize: '12px', 
          fontWeight: '500'
        }}>
          Độ mạnh: {label}
        </span>
        <span style={{ 
          color: '#868E96', 
          fontSize: '11px'
        }}>
          {strength}%
        </span>
      </div>
      {suggestions.length > 0 && (
        <div style={{ 
          marginTop: '8px', 
          padding: '8px 12px',
          backgroundColor: bgColor,
          borderRadius: '6px',
          fontSize: '11px',
          color: '#495057'
        }}>
          <strong>Gợi ý:</strong>
          <ul style={{ margin: '4px 0 0 0', paddingLeft: '20px' }}>
            {suggestions.map((suggestion, idx) => (
              <li key={idx}>{suggestion}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

