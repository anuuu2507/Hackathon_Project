import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';

interface User {
  id: string;
  name: string;
  email: string;
  phone: string;
  address: string;
  aadhaarLast4: string;
  gender: 'female';
  skills: string[];
  profileImage?: string;
  credits: number;
  rating: number;
  reviewCount: number;
  isVerified: boolean;
  workHistory: WorkItem[];
  availability: string;
  deliveryPreference: 'pickup' | 'delivery' | 'online' | 'all';
  radius: number;
}

interface WorkItem {
  id: string;
  title: string;
  description: string;
  status: 'completed' | 'in-progress' | 'pending';
  date: string;
  amount: number;
  rating?: number;
  review?: string;
  customerName: string;
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  register: (userData: Partial<User>) => Promise<boolean>;
  logout: () => void;
  updateUser: (data: Partial<User>) => void;
  addCredits: (amount: number) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Mock user data for demo
const mockUser: User = {
  id: '1',
  name: 'Priya Sharma',
  email: 'priya@example.com',
  phone: '+91 98765 43210',
  address: 'Hyderabad, Telangana',
  aadhaarLast4: '1234',
  gender: 'female',
  skills: ['Stitching', 'Tailoring', 'Home Cooking'],
  credits: 2500,
  rating: 4.8,
  reviewCount: 47,
  isVerified: true,
  workHistory: [
    {
      id: '1',
      title: 'Blouse Stitching',
      description: 'Traditional blouse with embroidery work',
      status: 'completed',
      date: '2024-01-15',
      amount: 500,
      rating: 5,
      review: 'Excellent work! Very professional.',
      customerName: 'Lakshmi',
    },
    {
      id: '2',
      title: 'Home Cooked Meal',
      description: 'South Indian thali for family gathering',
      status: 'completed',
      date: '2024-01-10',
      amount: 800,
      rating: 5,
      review: 'Delicious food! Will order again.',
      customerName: 'Sunita',
    },
  ],
  availability: '9 AM - 6 PM',
  deliveryPreference: 'all',
  radius: 5,
};

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('feminine-shakthi-user');
    return saved ? JSON.parse(saved) : null;
  });

  const isAuthenticated = !!user;

  useEffect(() => {
    if (user) {
      localStorage.setItem('feminine-shakthi-user', JSON.stringify(user));
    } else {
      localStorage.removeItem('feminine-shakthi-user');
    }
  }, [user]);

  const login = async (email: string, password: string): Promise<boolean> => {
    try {
      const response = await fetch('http://localhost:5000/api/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (data.success && data.user) {
        setUser(data.user);
        return true;
      }
      return false;
    } catch (error) {
      console.error('Login error:', error);
      return false;
    }
  };

  const register = async (userData: Partial<User>): Promise<boolean> => {
    try {
      const response = await fetch('http://localhost:5000/api/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      });

      const data = await response.json();

      if (data.success && data.user) {
        setUser(data.user);
        return true;
      }
      return false;
    } catch (error) {
      console.error('Registration error:', error);
      return false;
    }
  };

  const logout = () => {
    setUser(null);
  };

  const updateUser = (data: Partial<User>) => {
    if (user) {
      setUser({ ...user, ...data });
    }
  };

  const addCredits = (amount: number) => {
    if (user) {
      setUser({ ...user, credits: user.credits + amount });
    }
  };

  return (
    <AuthContext.Provider value={{ user, isAuthenticated, login, register, logout, updateUser, addCredits }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
