/**
 * Main Application Router
 * Defines all routes and their access controls
 */

import { Routes, Route, Navigate } from 'react-router-dom'
import { MainLayout } from '@/components/layout'
import { AuthInitializer, ProtectedRoute } from '@/components/auth'
import { PageErrorBoundary } from '@/components/ErrorBoundary'
import {
  LoginPage,
  RegisterPage,
  ForgotPasswordPage,
  ResetPasswordPage,
  DashboardPage,
  NotFoundPage,
  UnauthorizedPage,
  SubjectsListPage,
  SubjectDetailPage,
  SubjectFormPage,
  SubjectUnitsPage,
  UniversitiesListPage,
  UniversityDetailPage,
  UniversityFormPage,
  FacultyDetailPage,
  FacultyFormPage,
  CareerDetailPage,
  CareerFormPage,
  AcademicBrowserPage,
  GeneratorWizardPage,
} from '@/pages'

function App() {
  return (
    <PageErrorBoundary>
      <AuthInitializer>
        <Routes>
          {/* Public Routes - Auth */}
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password" element={<ResetPasswordPage />} />
          <Route path="/unauthorized" element={<UnauthorizedPage />} />

          {/* Protected Routes */}
          <Route
            element={
              <ProtectedRoute>
                <MainLayout />
              </ProtectedRoute>
            }
          >
            {/* Dashboard */}
            <Route path="/dashboard" element={<DashboardPage />} />

            {/* Universities - Academic Hierarchy */}
            <Route path="/universities" element={<UniversitiesListPage />} />
            <Route path="/universities/new" element={<UniversityFormPage />} />
            <Route path="/universities/:id" element={<UniversityDetailPage />} />
            <Route path="/universities/:id/edit" element={<UniversityFormPage />} />

            {/* Academic Browser - Unified Management */}
            <Route path="/academic" element={<AcademicBrowserPage />} />

            {/* Content Generator - Asistente Guiado */}
            <Route path="/generator" element={<GeneratorWizardPage />} />

            {/* Faculties */}
            <Route path="/universities/:universityId/faculties/new" element={<FacultyFormPage />} />
            <Route path="/universities/:universityId/faculties/:facultyId" element={<FacultyDetailPage />} />
            <Route path="/universities/:universityId/faculties/:facultyId/edit" element={<FacultyFormPage />} />

            {/* Careers */}
            <Route path="/universities/:universityId/faculties/:facultyId/careers/new" element={<CareerFormPage />} />
            <Route path="/universities/:universityId/faculties/:facultyId/careers/:careerId" element={<CareerDetailPage />} />
            <Route path="/universities/:universityId/faculties/:facultyId/careers/:careerId/edit" element={<CareerFormPage />} />

            {/* Subjects */}
            <Route path="/subjects" element={<SubjectsListPage />} />
            <Route path="/subjects/new" element={<SubjectFormPage />} />
            <Route path="/subjects/:id" element={<SubjectDetailPage />} />
            <Route path="/subjects/:id/edit" element={<SubjectFormPage />} />
            <Route path="/subjects/:id/units" element={<SubjectUnitsPage />} />

            {/* Units (within subject context) */}
            <Route
              path="/subjects/:subjectId/units/new"
              element={<PlaceholderPage title="Nueva Unidad" />}
            />
            <Route
              path="/subjects/:subjectId/units/:unitId"
              element={<PlaceholderPage title="Detalle de Unidad" />}
            />
            <Route
              path="/subjects/:subjectId/units/:unitId/edit"
              element={<PlaceholderPage title="Editar Unidad" />}
            />

            {/* Content & Questions */}
            <Route path="/contents" element={<PlaceholderPage title="Contenidos" />} />
            <Route path="/contents/:unitId" element={<PlaceholderPage title="Contenido de Unidad" />} />
            <Route path="/questions" element={<PlaceholderPage title="Banco de Preguntas" />} />
            <Route path="/questions/:unitId" element={<PlaceholderPage title="Preguntas de Unidad" />} />

            {/* Workflows */}
            <Route path="/workflows" element={<PlaceholderPage title="Workflows" />} />
            <Route path="/workflows/:id" element={<PlaceholderPage title="Detalle de Workflow" />} />

            {/* Admin Routes */}
            <Route path="/users" element={<PlaceholderPage title="Usuarios" />} />

            {/* Settings & Profile */}
            <Route path="/settings" element={<PlaceholderPage title="Configuracion" />} />
            <Route path="/profile" element={<PlaceholderPage title="Mi Perfil" />} />
          </Route>

          {/* Redirects */}
          <Route path="/" element={<Navigate to="/dashboard" replace />} />

          {/* 404 */}
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </AuthInitializer>
    </PageErrorBoundary>
  )
}

/**
 * Temporary placeholder for routes not yet implemented
 */
function PlaceholderPage({ title }: { title: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-16">
      <div className="text-center max-w-md">
        <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg
            className="w-8 h-8 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"
            />
          </svg>
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">{title}</h1>
        <p className="text-gray-500">
          Esta seccion esta en desarrollo y estara disponible proximamente.
        </p>
      </div>
    </div>
  )
}

export default App