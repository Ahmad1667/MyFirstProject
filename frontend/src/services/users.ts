import type { User } from './auth'

export interface UserCreate {
  name: string
  email: string
  password: string
}

export interface UserUpdate {
  name: string
  email: string
}

async function request<T>(
  path: string,
  token: string,
  method = 'GET',
  body?: UserCreate | UserUpdate,
): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: body ? JSON.stringify(body) : undefined,
  })

  if (!response.ok) {
    switch (response.status) {
      case 401:
        throw new Error('انتهت الجلسة، يرجى تسجيل الدخول مجدداً')
      case 403:
        throw new Error('ليس لديك صلاحية لتنفيذ هذه العملية')
      case 404:
        throw new Error('المستخدم غير موجود')
      case 409:
        throw new Error('البريد الإلكتروني مستخدم بالفعل')
      case 422:
        throw new Error('يرجى التأكد من صحة البيانات')
      default:
        throw new Error('تعذر تنفيذ العملية')
    }
  }

  if (response.status === 204) {
    return undefined as T
  }

  return response.json() as Promise<T>
}

export function getUsers(token: string): Promise<User[]> {
  return request<User[]>('/users', token)
}

export function getUser(
  token: string,
  id: number,
): Promise<User> {
  return request<User>(`/users/${id}`, token)
}

export function createUser(
  token: string,
  data: UserCreate,
): Promise<User> {
  return request<User>('/users', token, 'POST', data)
}

export function updateUser(
  token: string,
  id: number,
  data: UserUpdate,
): Promise<User> {
  return request<User>(`/users/${id}`, token, 'PUT', data)
}

export async function deleteUser(
  token: string,
  id: number,
): Promise<void> {
  await request<unknown>(`/users/${id}`, token, 'DELETE')
}
