import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  BookOpen,
  FileText,
  HelpCircle,
  Settings,
  Building2,
  Users,
  Activity,
  GraduationCap,
  FolderTree,
  Sparkles,
} from 'lucide-react'
import { cn } from '@/utils/cn'
import { useAuthStore } from '@/stores/authStore'

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard, roles: ['admin', 'engineer', 'teacher'] },
]

const academicNavigation = [
  { name: 'Estructura', href: '/academic', icon: FolderTree, roles: ['admin', 'engineer'] },
  { name: 'Universidades', href: '/universities', icon: Building2, roles: ['admin', 'engineer', 'teacher'] },
  { name: 'Materias', href: '/subjects', icon: BookOpen, roles: ['admin', 'engineer', 'teacher'] },
]

const contentNavigation = [
  { name: 'Generador', href: '/generator', icon: Sparkles, roles: ['admin', 'engineer'] },
  { name: 'Contenidos', href: '/contents', icon: FileText, roles: ['admin', 'engineer', 'teacher'] },
  { name: 'Preguntas', href: '/questions', icon: HelpCircle, roles: ['admin', 'engineer', 'teacher'] },
  { name: 'Workflows', href: '/workflows', icon: Activity, roles: ['admin', 'engineer'] },
]

const adminNavigation = [
  { name: 'Usuarios', href: '/users', icon: Users, roles: ['admin'] },
  { name: 'Configuración', href: '/settings', icon: Settings, roles: ['admin'] },
]

interface SidebarProps {
  isOpen: boolean
}

export function Sidebar({ isOpen }: SidebarProps) {
  const { user } = useAuthStore()

  const filterByRole = (items: typeof navigation) => {
    if (!user) return []
    return items.filter((item) => item.roles.includes(user.role))
  }

  const visibleNavigation = filterByRole(navigation)
  const visibleAcademicNavigation = filterByRole(academicNavigation)
  const visibleContentNavigation = filterByRole(contentNavigation)
  const visibleAdminNavigation = filterByRole(adminNavigation)

  return (
    <aside
      className={cn(
        'fixed left-0 top-16 h-[calc(100vh-4rem)] bg-white border-r border-gray-200 transition-all duration-300 z-40',
        isOpen ? 'w-64' : 'w-0 lg:w-20'
      )}
    >
      <nav className="flex flex-col h-full p-4 overflow-hidden">
        <div className="flex-1 space-y-1">
          {visibleNavigation.map((item) => (
            <NavLink
              key={item.name}
              to={item.href}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-primary-50 text-primary-700'
                    : 'text-gray-700 hover:bg-gray-100'
                )
              }
            >
              <item.icon className="h-5 w-5 flex-shrink-0" />
              <span className={cn('whitespace-nowrap', !isOpen && 'lg:hidden')}>
                {item.name}
              </span>
            </NavLink>
          ))}

          {visibleAcademicNavigation.length > 0 && (
            <>
              <div className="my-4 border-t border-gray-200" />
              <div
                className={cn(
                  'px-3 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider',
                  !isOpen && 'lg:hidden'
                )}
              >
                Académico
              </div>
              {visibleAcademicNavigation.map((item) => (
                <NavLink
                  key={item.name}
                  to={item.href}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                      isActive
                        ? 'bg-primary-50 text-primary-700'
                        : 'text-gray-700 hover:bg-gray-100'
                    )
                  }
                >
                  <item.icon className="h-5 w-5 flex-shrink-0" />
                  <span className={cn('whitespace-nowrap', !isOpen && 'lg:hidden')}>
                    {item.name}
                  </span>
                </NavLink>
              ))}
            </>
          )}

          {visibleContentNavigation.length > 0 && (
            <>
              <div className="my-4 border-t border-gray-200" />
              <div
                className={cn(
                  'px-3 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider',
                  !isOpen && 'lg:hidden'
                )}
              >
                Generación
              </div>
              {visibleContentNavigation.map((item) => (
                <NavLink
                  key={item.name}
                  to={item.href}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                      isActive
                        ? 'bg-primary-50 text-primary-700'
                        : 'text-gray-700 hover:bg-gray-100'
                    )
                  }
                >
                  <item.icon className="h-5 w-5 flex-shrink-0" />
                  <span className={cn('whitespace-nowrap', !isOpen && 'lg:hidden')}>
                    {item.name}
                  </span>
                </NavLink>
              ))}
            </>
          )}

          {visibleAdminNavigation.length > 0 && (
            <>
              <div className="my-4 border-t border-gray-200" />
              <div
                className={cn(
                  'px-3 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider',
                  !isOpen && 'lg:hidden'
                )}
              >
                Administración
              </div>
              {visibleAdminNavigation.map((item) => (
                <NavLink
                  key={item.name}
                  to={item.href}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                      isActive
                        ? 'bg-primary-50 text-primary-700'
                        : 'text-gray-700 hover:bg-gray-100'
                    )
                  }
                >
                  <item.icon className="h-5 w-5 flex-shrink-0" />
                  <span className={cn('whitespace-nowrap', !isOpen && 'lg:hidden')}>
                    {item.name}
                  </span>
                </NavLink>
              ))}
            </>
          )}
        </div>

        <div className="pt-4 border-t border-gray-200">
          <div
            className={cn(
              'flex items-center gap-3 px-3 py-2',
              !isOpen && 'lg:justify-center'
            )}
          >
            <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
              <GraduationCap className="h-4 w-4 text-primary-600" />
            </div>
            <div className={cn('overflow-hidden', !isOpen && 'lg:hidden')}>
              <p className="text-sm font-medium text-gray-900 truncate">
                {user?.first_name} {user?.last_name}
              </p>
              <p className="text-xs text-gray-500 capitalize">{user?.role}</p>
            </div>
          </div>
        </div>
      </nav>
    </aside>
  )
}