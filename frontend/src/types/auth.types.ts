export type UserRole = 'admin' | 'operator' | 'commuter';

export interface AuthTokenPayload {
  access_token: string;
  token_type: string;
  role: UserRole;
  user_id: number;
  name: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}
