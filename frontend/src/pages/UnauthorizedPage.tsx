import { Link } from 'react-router-dom'
import { ShieldX, Home, ArrowLeft } from 'lucide-react'
import { Button } from '@/components/ui'

export function UnauthorizedPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
      <div className="text-center">
        <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto">
          <ShieldX className="h-8 w-8 text-red-600" />
        </div>
        <h2 className="text-2xl font-bold text-gray-900 mt-6">
          Acceso Denegado
        </h2>
        <p className="text-gray-500 mt-2 max-w-md">
          No tienes permisos para acceder a esta página. Contacta al administrador
          si crees que esto es un error.
        </p>
        <div className="flex items-center justify-center gap-4 mt-8">
          <Button variant="outline" onClick={() => window.history.back()}>
            <ArrowLeft className="h-4 w-4 mr-2" />
            Volver
          </Button>
          <Link to="/dashboard">
            <Button>
              <Home className="h-4 w-4 mr-2" />
              Ir al Dashboard
            </Button>
          </Link>
        </div>
      </div>
    </div>
  )
}