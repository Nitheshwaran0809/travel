// API Types
export interface User {
  id: number;
  name: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

// Itinerary Types
export type BudgetRange = 'low' | 'medium' | 'high' | 'custom';
export type TimeSlot = 'morning' | 'afternoon' | 'evening';
export type ItineraryStatus = 'draft' | 'completed' | 'archived';

export interface Activity {
  id: number;
  day_id: number;
  name: string;
  description?: string;
  category?: string;
  location?: string;
  estimated_cost?: number;
  duration_hours?: number;
  time_slot?: TimeSlot;
  start_time?: string;
  end_time?: string;
  priority: number;
  booking_required: boolean;
  booking_url?: string;
  tips?: string;
  created_at: string;
  updated_at?: string;
}

export interface Hotel {
  id: number;
  itinerary_id: number;
  name: string;
  description?: string;
  location?: string;
  price_range?: string;
  price_per_night?: number;
  rating?: number;
  amenities?: string[];
  booking_url?: string;
  image_url?: string;
  recommended_for?: string;
  distance_from_center?: number;
  created_at: string;
  updated_at?: string;
}

export interface ItineraryDay {
  id: number;
  itinerary_id: number;
  day_number: number;
  date?: string;
  theme?: string;
  notes?: string;
  activities: Activity[];
  created_at: string;
  updated_at?: string;
}

export interface Itinerary {
  id: number;
  user_id: number;
  title: string;
  destination: string;
  start_date?: string;
  end_date?: string;
  duration_days: number;
  budget_range: BudgetRange;
  budget_amount?: number;
  interests: string[];
  number_of_travelers: number;
  travel_dates?: string;
  status: ItineraryStatus;
  ai_generated: boolean;
  days: ItineraryDay[];
  hotels: Hotel[];
  created_at: string;
  updated_at?: string;
}

// Request Types
export interface CreateItineraryRequest {
  title: string;
  destination: string;
  start_date?: string;
  end_date?: string;
  duration_days: number;
  budget_range: BudgetRange;
  budget_amount?: number;
  interests: string[];
  number_of_travelers: number;
  travel_dates?: string;
}

export interface AIItineraryRequest {
  destination: string;
  duration_days: number;
  budget_range: BudgetRange;
  budget_amount?: number;
  interests: string[];
  number_of_travelers: number;
  travel_dates?: string;
  additional_preferences?: string;
}

export interface UpdateItineraryRequest {
  title?: string;
  destination?: string;
  start_date?: string;
  end_date?: string;
  duration_days?: number;
  budget_range?: BudgetRange;
  budget_amount?: number;
  interests?: string[];
  number_of_travelers?: number;
  travel_dates?: string;
  status?: ItineraryStatus;
}

export interface CreateActivityRequest {
  name: string;
  description?: string;
  category?: string;
  location?: string;
  estimated_cost?: number;
  duration_hours?: number;
  time_slot?: TimeSlot;
  start_time?: string;
  end_time?: string;
  priority?: number;
  booking_required?: boolean;
  booking_url?: string;
  tips?: string;
}

export interface UpdateActivityRequest {
  name?: string;
  description?: string;
  category?: string;
  location?: string;
  estimated_cost?: number;
  duration_hours?: number;
  time_slot?: TimeSlot;
  start_time?: string;
  end_time?: string;
  priority?: number;
  booking_required?: boolean;
  booking_url?: string;
  tips?: string;
}

export interface CreateHotelRequest {
  name: string;
  description?: string;
  location?: string;
  price_range?: string;
  price_per_night?: number;
  rating?: number;
  amenities?: string[];
  booking_url?: string;
  image_url?: string;
  recommended_for?: string;
  distance_from_center?: number;
}

// UI Types
export interface LoadingState {
  isLoading: boolean;
  message?: string;
}

export interface ErrorState {
  hasError: boolean;
  message?: string;
}

// Form Types
export interface ItineraryFormData {
  destination: string;
  duration_days: number;
  budget_range: BudgetRange;
  budget_amount?: number;
  interests: string[];
  number_of_travelers: number;
  travel_dates?: string;
  additional_preferences?: string;
}

// Interest Categories
export const INTEREST_CATEGORIES = [
  'adventure',
  'culture',
  'food',
  'relaxation',
  'nightlife',
  'nature',
  'history',
  'art',
  'shopping',
  'photography',
  'sports',
  'wellness',
  'family',
  'romance',
  'business'
] as const;

export type InterestCategory = typeof INTEREST_CATEGORIES[number];

// Budget Ranges
export const BUDGET_RANGES = [
  { value: 'low' as BudgetRange, label: 'Budget ($50-100/day)', description: 'Hostels, street food, public transport' },
  { value: 'medium' as BudgetRange, label: 'Mid-range ($100-250/day)', description: '3-star hotels, local restaurants, mix of transport' },
  { value: 'high' as BudgetRange, label: 'Luxury ($250+/day)', description: '4-5 star hotels, fine dining, private transport' },
  { value: 'custom' as BudgetRange, label: 'Custom Budget', description: 'Set your own daily budget' }
];

// API Response Types
export interface ApiResponse<T> {
  data?: T;
  message?: string;
  error?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}
