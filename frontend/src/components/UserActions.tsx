import { useState } from 'react'
import type { FormEvent } from 'react'
import type { User } from '../services/auth'
import {
  createUser,
  updateUser,
  deleteUser,
} from '../services/users'

interface Props {
  token: string
  users: User[]
  onChanged: () => Promise<void>
}

export default function UserActions({
  token,
  users,
  onChanged,
}: Props) {
  const [mode, setMode] = useState<'create' | 'edit' | null>(null)
  const [selected, setSelected] = useState<User | null>(null)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  function openCreate() {
    setSelected(null)
    setName('')
    setEmail('')
    setPassword('')
    setError('')
    setMessage('')
    setMode('create')
  }

  function openEdit(user: User) {
    setSelected(user)
    setName(user.name)
    setEmail(user.email)
    setPassword('')
    setError('')
    setMessage('')
    setMode('edit')
  }

  async function handleSave(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return

    setBusy(true)
    setError('')
    setMessage('')

    try {
      if (mode === 'create') {
        await createUser(token, { name, email, password })
      } else if (mode === 'edit' && selected) {
        await updateUser(token, selected.id, { name, email })
      } else {
        return
      }

      setMode(null)
      setPassword('')
      setMessage('تم حفظ البيانات بنجاح')

      try {
        await onChanged()
      } catch {
        setError('تم الحفظ، لكن تعذر تحديث القائمة')
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'تعذر حفظ البيانات',
      )
    } finally {
      setBusy(false)
    }
  }

  async function handleDelete(user: User) {
    if (busy || user.is_admin) return

    if (!window.confirm(`هل تريد حذف المستخدم ${user.name}؟`)) {
      return
    }

    setBusy(true)
    setError('')
    setMessage('')

    try {
      await deleteUser(token, user.id)
      setMessage('تم حذف المستخدم بنجاح')

      try {
        await onChanged()
      } catch {
        setError('تم الحذف، لكن تعذر تحديث القائمة')
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'تعذر حذف المستخدم',
      )
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="mt-6 space-y-5">
      <button
        onClick={openCreate}
        disabled={busy}
        className="rounded-lg bg-blue-600 px-5 py-3 font-semibold hover:bg-blue-500 disabled:opacity-50"
      >
        + إضافة مستخدم
      </button>

      {error && (
        <p role="alert" className="rounded-lg bg-red-500/10 p-3 text-red-400">
          {error}
        </p>
      )}

      {message && (
        <p role="status" className="rounded-lg bg-emerald-500/10 p-3 text-emerald-400">
          {message}
        </p>
      )}

      {mode && (
        <form
          onSubmit={handleSave}
          className="space-y-4 rounded-xl border border-slate-700 bg-slate-800 p-5"
        >
          <h3 className="text-xl font-bold">
            {mode === 'create' ? 'إضافة مستخدم جديد' : 'تعديل المستخدم'}
          </h3>

          <label className="block">
            الاسم
            <input
              value={name}
              onChange={(event) => setName(event.target.value)}
              required
              disabled={busy}
              className="mt-2 w-full rounded-lg border border-slate-600 bg-slate-900 p-3"
            />
          </label>

          <label className="block">
            البريد الإلكتروني
            <input
              type="email"
              dir="ltr"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
              disabled={busy}
              className="mt-2 w-full rounded-lg border border-slate-600 bg-slate-900 p-3"
            />
          </label>

          {mode === 'create' && (
            <label className="block">
              كلمة المرور
              <input
                type="password"
                dir="ltr"
                autoComplete="new-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                minLength={15}
                maxLength={128}
                required
                disabled={busy}
                className="mt-2 w-full rounded-lg border border-slate-600 bg-slate-900 p-3"
              />
              <span className="mt-2 block text-xs text-slate-400">
                15 حرفاً على الأقل
              </span>
            </label>
          )}

          <div className="flex gap-3">
            <button
              type="submit"
              disabled={busy}
              className="rounded-lg bg-emerald-600 px-5 py-2 disabled:opacity-50"
            >
              {busy ? 'جاري الحفظ...' : 'حفظ'}
            </button>

            <button
              type="button"
              disabled={busy}
              onClick={() => {
                setMode(null)
                setPassword('')
                setError('')
              }}
              className="rounded-lg bg-slate-600 px-5 py-2"
            >
              إلغاء
            </button>
          </div>
        </form>
      )}

      <div className="space-y-3">
        {users.map((user) => (
          <div
            key={user.id}
            className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-700 p-4"
          >
            <div className="min-w-0">
              <p className="font-semibold">{user.name}</p>
              <p className="break-all text-sm text-slate-400">
                {user.email}
              </p>
            </div>

            <div className="flex gap-2">
              <button
                onClick={() => openEdit(user)}
                disabled={busy}
                className="rounded-lg bg-blue-600 px-4 py-2 disabled:opacity-50"
              >
                تعديل
              </button>

              <button
                onClick={() => handleDelete(user)}
                disabled={busy || user.is_admin || mode !== null}
                className="rounded-lg bg-red-600 px-4 py-2 disabled:opacity-30"
              >
                حذف
              </button>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
