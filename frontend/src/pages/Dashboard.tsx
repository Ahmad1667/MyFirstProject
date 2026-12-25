import { useEffect, useState } from 'react'
import type { User } from '../services/auth'
import { getUsers } from '../services/users'
import UserActions from '../components/UserActions'

interface Props {
  user: User
  token: string
  onLogout: () => void
}

export default function Dashboard({
  user,
  token,
  onLogout,
}: Props) {
  const [users, setUsers] = useState<User[]>([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(user.is_admin)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!user.is_admin) return

    let cancelled = false

    getUsers(token)
      .then((data) => {
        if (!cancelled) setUsers(data)
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(
            err instanceof Error ? err.message : 'تعذر تحميل المستخدمين',
          )
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [token, user.is_admin])

  async function refreshUsers() {
    const data = await getUsers(token)
    setUsers(data)
    setError('')
  }

  const filteredUsers = users.filter((item) =>
    `${item.name} ${item.email}`
      .toLowerCase()
      .includes(search.trim().toLowerCase()),
  )

  const stats = [
    { label: 'إجمالي المستخدمين', value: users.length },
    { label: 'الحسابات النشطة', value: users.filter(u => u.is_active).length },
    { label: 'المديرون', value: users.filter(u => u.is_admin).length },
    { label: 'الحسابات غير النشطة', value: users.filter(u => !u.is_active).length },
  ]

  return (
    <main dir="rtl" className="min-h-screen bg-slate-950 text-white md:flex">
      <aside className="border-b border-slate-800 bg-slate-900 p-6 md:min-h-screen md:w-64 md:border-b-0 md:border-l">
        <h1 className="text-2xl font-bold text-blue-400">
          MyFirstProject
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          نظام إدارة المستخدمين
        </p>

        <div className="mt-8 rounded-lg bg-blue-600/15 p-3 text-blue-400">
          لوحة التحكم
        </div>

        <div className="mt-6 border-t border-slate-700 pt-6">
          <p className="font-semibold">{user.name}</p>
          <p className="mt-2 break-all text-xs text-slate-400">
            {user.email}
          </p>
          <p className="mt-2 text-sm text-emerald-400">
            {user.is_admin ? 'مدير النظام' : 'مستخدم'}
          </p>
        </div>

        <button
          onClick={onLogout}
          className="mt-8 w-full rounded-lg bg-red-600 py-3 hover:bg-red-500"
        >
          تسجيل الخروج
        </button>
      </aside>

      <section className="min-w-0 flex-1 p-6">
        <header className="mb-8">
          <h2 className="text-3xl font-bold">
            أهلاً بك، {user.name}
          </h2>
          <p className="mt-2 text-slate-400">
            لوحة التحكم الرئيسية
          </p>
        </header>

        {user.is_admin ? (
          <>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {stats.map((stat) => (
                <article
                  key={stat.label}
                  className="rounded-xl border border-slate-700 bg-slate-900 p-5"
                >
                  <p className="text-sm text-slate-400">
                    {stat.label}
                  </p>
                  <p className="mt-3 text-3xl font-bold text-blue-400">
                    {loading || error ? '—' : stat.value}
                  </p>
                </article>
              ))}
            </div>

            <section className="mt-8 rounded-xl border border-slate-700 bg-slate-900 p-5">
              <h3 className="text-xl font-bold">
                إدارة المستخدمين
              </h3>

              <input
                type="search"
                aria-label="البحث عن مستخدم"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="ابحث بالاسم أو البريد الإلكتروني..."
                className="mt-5 w-full rounded-lg border border-slate-700 bg-slate-800 p-3 outline-none focus:border-blue-500"
              />

              {loading && (
                <p role="status" className="mt-6 text-blue-400">
                  جاري تحميل المستخدمين...
                </p>
              )}

              {error && (
                <p role="alert" className="mt-6 text-red-400">
                  {error}
                </p>
              )}

              {!loading && !error && (
                <UserActions
                  token={token}
                  users={filteredUsers}
                  onChanged={refreshUsers}
                />
              )}

              {!loading && !error && (
                <div className="mt-6 overflow-x-auto">
                  <table className="w-full text-right text-sm">
                    <thead className="border-b border-slate-700 text-slate-400">
                      <tr>
                        <th className="p-3">ID</th>
                        <th className="p-3">الاسم</th>
                        <th className="p-3">البريد الإلكتروني</th>
                        <th className="p-3">الصلاحية</th>
                        <th className="p-3">الحالة</th>
                      </tr>
                    </thead>

                    <tbody>
                      {filteredUsers.map((item) => (
                        <tr
                          key={item.id}
                          className="border-b border-slate-800 hover:bg-slate-800"
                        >
                          <td className="p-3">{item.id}</td>
                          <td className="p-3">{item.name}</td>
                          <td className="p-3">{item.email}</td>
                          <td className="p-3 text-blue-400">
                            {item.is_admin ? 'مدير' : 'مستخدم'}
                          </td>
                          <td className={`p-3 ${item.is_active ? 'text-emerald-400' : 'text-red-400'}`}>
                            {item.is_active ? 'نشط' : 'غير نشط'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>

                  {filteredUsers.length === 0 && (
                    <p className="p-6 text-center text-slate-400">
                      لا توجد نتائج
                    </p>
                  )}
                </div>
              )}
            </section>
          </>
        ) : (
          <section className="rounded-xl border border-slate-700 bg-slate-900 p-6">
            <p className="text-emerald-400">
              تم تسجيل الدخول بنجاح
            </p>
            <p className="mt-3 text-slate-400">
              حسابك لا يملك صلاحيات إدارة المستخدمين.
            </p>
          </section>
        )}
      </section>
    </main>
  )
}
