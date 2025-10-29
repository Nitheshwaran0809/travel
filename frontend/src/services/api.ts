import axios from 'axios';
import type {
  User,
  LoginRequest,
  RegisterRequest,
  AuthResponse,
  Itinerary,
  CreateItineraryRequest,
  UpdateItineraryRequest,
  AIItineraryRequest,
  CreateActivityRequest,
  UpdateActivityRequest,
  Activity,
  CreateHotelRequest,
  Hotel,
} from '@/types';

const API_BASE_URL = 'http://127.0.0.1:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers = config.headers || {};
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: async (credentials: LoginRequest): Promise<AuthResponse> => {
    try {
      const formData = new URLSearchParams();
      formData.append('username', credentials.username);
      formData.append('password', credentials.password);

      const response = await api.post<AuthResponse>('/api/auth/login', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      });
      return response.data;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  },

  register: async (userData: RegisterRequest): Promise<User> => {
    const response = await api.post<User>('/api/auth/register', userData);
    return response.data;
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<User>('/api/auth/me');
    return response.data;
  },

  verifyToken: async (): Promise<{ valid: boolean; user_id: number }> => {
    const response = await api.get('/api/auth/verify');
    return response.data;
  },
};

// Users API
export const usersAPI = {
  getProfile: async (): Promise<User> => {
    const response = await api.get<User>('/users/profile');
    return response.data;
  },

  updateProfile: async (userData: Partial<User>): Promise<User> => {
    const response = await api.put<User>('/users/profile', userData);
    return response.data;
  },

  deleteAccount: async (): Promise<{ message: string }> => {
    const response = await api.delete('/users/profile');
    return response.data;
  },
};

// Itineraries API
export const itinerariesAPI = {
  generateAI: async (request: AIItineraryRequest): Promise<Itinerary> => {
    const response = await api.post<Itinerary>('/itineraries/generate', request);
    return response.data;
  },

  create: async (itinerary: CreateItineraryRequest): Promise<Itinerary> => {
    const response = await api.post<Itinerary>('/itineraries/', itinerary);
    return response.data;
  },

  getAll: async (skip = 0, limit = 100): Promise<Itinerary[]> => {
    const response = await api.get<Itinerary[]>(`/itineraries/?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  getById: async (id: number): Promise<Itinerary> => {
    const response = await api.get<Itinerary>(`/itineraries/${id}`);
    return response.data;
  },

  update: async (id: number, updates: UpdateItineraryRequest): Promise<Itinerary> => {
    const response = await api.put<Itinerary>(`/itineraries/${id}`, updates);
    return response.data;
  },

  delete: async (id: number): Promise<{ message: string }> => {
    const response = await api.delete(`/itineraries/${id}`);
    return response.data;
  },

  exportPDF: async (id: number): Promise<Blob> => {
    const response = await api.get(`/itineraries/${id}/export-pdf`, {
      responseType: 'blob',
    });
    return response.data;
  },

  regenerateDay: async (dayId: number): Promise<{ message: string; data: { day_id: number } }> => {
    const response = await api.post(`/itineraries/days/${dayId}/regenerate`);
    return response.data;
  },
};

// Activities API
export const activitiesAPI = {
  create: async (dayId: number, activity: CreateActivityRequest): Promise<Activity> => {
    const response = await api.post<Activity>(`/itineraries/days/${dayId}/activities`, activity);
    return response.data;
  },

  update: async (id: number, updates: UpdateActivityRequest): Promise<Activity> => {
    const response = await api.put<Activity>(`/itineraries/activities/${id}`, updates);
    return response.data;
  },

  delete: async (id: number): Promise<{ message: string }> => {
    const response = await api.delete(`/itineraries/activities/${id}`);
    return response.data;
  },
};

// Hotels API
export const hotelsAPI = {
  create: async (itineraryId: number, hotel: CreateHotelRequest): Promise<Hotel> => {
    const response = await api.post<Hotel>(`/itineraries/${itineraryId}/hotels`, hotel);
    return response.data;
  },
};

// Utility functions
export const downloadPDF = async (itineraryId: number, filename?: string) => {
  try {
    const blob = await itinerariesAPI.exportPDF(itineraryId);
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename || `itinerary-${itineraryId}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  } catch (error) {
    console.error('Error downloading PDF:', error);
    throw error;
  }
};

export default api;
