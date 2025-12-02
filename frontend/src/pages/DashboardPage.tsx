/**
 * Dashboard Page
 * Main overview page with stats and recent activity
 */

import { Link } from 'react-router-dom'
import {
  BookOpen,
  FileText,
  HelpCircle,
  Activity,
  ArrowRight,
  CheckCircle,
  Clock,
  AlertCircle,
  RefreshCw,
} from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle, Badge, Button, Skeleton } from '@/components/ui'
import { useAuthStore } from '@/stores/authStore'
import { useSubjects } from '@/hooks/useSubjects'
import { useWorkflows } from '@/hooks/useContent'
import type { Subject, Workflow } from '@/types'

// ============================================================================
// Stat Card Component
// ============================================================================

interface StatCardProps {
  title: string
  value: string | number
  icon: React.ElementType
  description?: string
  href?: string
  isLoading?: boolean
}

function StatCard({ title, value, icon: Icon, description, href, isLoading }: StatCardProps) {
  const content = (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-500 font-medium">{title}</p>
            {isLoading ? (
              <Skeleton className="h-9 w-16 mt-1" />
            ) : (
              <p className="text-3xl font-bold text-gray-900 mt-1">{value}</p>
            )}
            {description && <p className="text-sm text-gray-500 mt-1">{description}</p>}
          </div>
          <div className="w-12 h-12 bg-primary-100 rounded-xl flex items-center justify-center">
            <Icon className="h-6 w-6 text-primary-600" />
          </div>
        </div>
      </CardContent>
    </Card>
  )

  if (href) {
    return <Link to={href}>{content}</Link>
  }

  return content
}

// ============================================================================
// Workflow Status Helpers
// ============================================================================

function getWorkflowStatusBadge(status: string) {
  switch (status) {
    case 'completed':
      return <Badge variant="success">Completado</Badge>
    case 'running':
      return <Badge variant="warning">En progreso</Badge>
    case 'failed':
      return <Badge variant="danger">Error</Badge>
    default:
      return <Badge>Pendiente</Badge>
  }
}

function getWorkflowIcon(status: string) {
  switch (status) {
    case 'completed':
      return <CheckCircle className="h-5 w-5 text-green-500" />
    case 'running':
      return <Clock className="h-5 w-5 text-yellow-500" />
    case 'failed':
      return <AlertCircle className="h-5 w-5 text-red-500" />
    default:
      return <Clock className="h-5 w-5 text-gray-400" />
  }
}

// ============================================================================
// Loading Skeleton
// ============================================================================

function ListSkeleton() {
  return (
    <div className="space-y-3">
      {[...Array(3)].map((_, i) => (
        <div key={i} className="flex items-center justify-between p-3 rounded-lg border border-gray-200">
          <div className="flex items-center gap-3">
            <Skeleton className="h-5 w-5 rounded-full" />
            <div>
              <Skeleton className="h-4 w-32 mb-1" />
              <Skeleton className="h-3 w-24" />
            </div>
          </div>
          <Skeleton className="h-6 w-20" />
        </div>
      ))}
    </div>
  )
}

// ============================================================================
// Error State Component
// ============================================================================

interface ErrorStateProps {
  message: string
  onRetry?: () => void
}

function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <div className="text-center py-8">
      <AlertCircle className="h-12 w-12 mx-auto mb-3 text-red-300" />
      <p className="text-gray-600 mb-3">{message}</p>
      {onRetry && (
        <Button variant="outline" size="sm" onClick={onRetry}>
          <RefreshCw className="h-4 w-4 mr-2" />
          Reintentar
        </Button>
      )}
    </div>
  )
}

// ============================================================================
// Recent Subjects Card
// ============================================================================

interface RecentSubjectsProps {
  subjects: Subject[]
  isLoading: boolean
  isError: boolean
  onRetry: () => void
}

function RecentSubjectsCard({ subjects, isLoading, isError, onRetry }: RecentSubjectsProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Materias Recientes</CardTitle>
        <Link
          to="/subjects"
          className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1"
        >
          Ver todas <ArrowRight className="h-4 w-4" />
        </Link>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <ListSkeleton />
        ) : isError ? (
          <ErrorState message="Error al cargar materias" onRetry={onRetry} />
        ) : subjects.length > 0 ? (
          <div className="space-y-3">
            {subjects.map((subject) => (
              <Link
                key={subject.id}
                to={`/subjects/${subject.id}`}
                className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 border border-gray-200"
              >
                <div>
                  <p className="font-medium text-gray-900">{subject.name}</p>
                  <p className="text-sm text-gray-500">{subject.code}</p>
                </div>
                <Badge
                  variant={
                    subject.status === 'completed'
                      ? 'success'
                      : subject.status === 'in_progress'
                      ? 'warning'
                      : 'default'
                  }
                >
                  {subject.status}
                </Badge>
              </Link>
            ))}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <BookOpen className="h-12 w-12 mx-auto mb-3 text-gray-300" />
            <p>No hay materias aun</p>
            <Link to="/subjects/new" className="text-primary-600 hover:underline text-sm">
              Crear primera materia
            </Link>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

// ============================================================================
// Recent Workflows Card
// ============================================================================

interface RecentWorkflowsProps {
  workflows: Workflow[]
  isLoading: boolean
  isError: boolean
  onRetry: () => void
}

function RecentWorkflowsCard({ workflows, isLoading, isError, onRetry }: RecentWorkflowsProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Workflows Recientes</CardTitle>
        <Link
          to="/workflows"
          className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1"
        >
          Ver todos <ArrowRight className="h-4 w-4" />
        </Link>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <ListSkeleton />
        ) : isError ? (
          <ErrorState message="Error al cargar workflows" onRetry={onRetry} />
        ) : workflows.length > 0 ? (
          <div className="space-y-3">
            {workflows.map((workflow) => (
              <Link
                key={workflow.id}
                to={`/workflows/${workflow.id}`}
                className="flex items-center justify-between p-3 rounded-lg border border-gray-200 hover:bg-gray-50"
              >
                <div className="flex items-center gap-3">
                  {getWorkflowIcon(workflow.status)}
                  <div>
                    <p className="font-medium text-gray-900 capitalize">
                      {workflow.type.replace('_', ' ')}
                    </p>
                    <p className="text-sm text-gray-500">
                      {new Date(workflow.started_at).toLocaleDateString()}
                    </p>
                  </div>
                </div>
                {getWorkflowStatusBadge(workflow.status)}
              </Link>
            ))}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <Activity className="h-12 w-12 mx-auto mb-3 text-gray-300" />
            <p>No hay workflows aun</p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

// ============================================================================
// Main Dashboard Page
// ============================================================================

export function DashboardPage() {
  const { user } = useAuthStore()

  // Use React Query hooks for data fetching
  const {
    data: subjectsData,
    isLoading: subjectsLoading,
    isError: subjectsError,
    refetch: refetchSubjects,
  } = useSubjects({ size: 5 })

  const {
    data: workflowsData,
    isLoading: workflowsLoading,
    isError: workflowsError,
    refetch: refetchWorkflows,
  } = useWorkflows({ size: 5 })

  // Compute stats from fetched data
  const subjects = subjectsData?.items ?? []
  const workflows = workflowsData?.items ?? []

  const stats = {
    totalSubjects: subjectsData?.total ?? 0,
    completedContent: subjects.filter((s) => s.status === 'completed').length,
    totalQuestions: 0, // TODO: Fetch from question bank endpoint
    activeWorkflows: workflows.filter((w) => w.status === 'running').length,
  }

  const isLoading = subjectsLoading || workflowsLoading

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Bienvenido, {user?.first_name}
        </h1>
        <p className="text-gray-500 mt-1">
          Aqui tienes un resumen de tu actividad en Aula AI
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Materias"
          value={stats.totalSubjects}
          icon={BookOpen}
          href="/subjects"
          isLoading={subjectsLoading}
        />
        <StatCard
          title="Contenido Generado"
          value={stats.completedContent}
          icon={FileText}
          href="/contents"
          isLoading={subjectsLoading}
        />
        <StatCard
          title="Bancos de Preguntas"
          value={stats.totalQuestions}
          icon={HelpCircle}
          href="/questions"
          isLoading={isLoading}
        />
        <StatCard
          title="Workflows Activos"
          value={stats.activeWorkflows}
          icon={Activity}
          href="/workflows"
          isLoading={workflowsLoading}
        />
      </div>

      {/* Recent Activity Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <RecentSubjectsCard
          subjects={subjects}
          isLoading={subjectsLoading}
          isError={subjectsError}
          onRetry={refetchSubjects}
        />
        <RecentWorkflowsCard
          workflows={workflows}
          isLoading={workflowsLoading}
          isError={workflowsError}
          onRetry={refetchWorkflows}
        />
      </div>
    </div>
  )
}