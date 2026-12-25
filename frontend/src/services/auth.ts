export interface User {
  id: number
  name: string
  email: string
  is_admin: boolean
  is_active: boolean
}

interface TokenResponse {
  access_token: string
  token_type: string
}

export async function login(
  email: string,
  password: string,
): Promise<string> {
  const response = await fetch('/api/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ email, password }),
  })

  if (!response.ok) {
    if (response.status === 401) {
      throw new Error('البريد الإلكتروني أو كلمة المرور غير صحيحة')
    }

    throw new Error('تعذر تسجيل الدخول، حاول مرة أخرى')
  }

  const data: TokenResponse = await response.json()

  if (!data.access_token || data.token_type.toLowerCase() !== 'bearer') {
    throw new Error('استجابة المصادقة غير صالحة')
  }

  return data.access_token
}

export async function getCurrentUser(
  token: string,
): Promise<User> {
  const response = await fetch('/api/auth/me', {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })

  if (!response.ok) {
    throw new Error('تعذر التحقق من الحساب')
  }

  return response.json()
}
