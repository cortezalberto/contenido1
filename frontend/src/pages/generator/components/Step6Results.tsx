/**
 * Step 6: Results Component
 * Display generation results and download options
 */

import { memo } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircle2, Download, ExternalLink, Loader2 } from 'lucide-react'
import { Button, Card, CardContent } from '@/components/ui'

// ============================================================================
// Props Interface
// ============================================================================

export interface Step6Props {
  generationComplete: boolean
}

// ============================================================================
// Main Component
// ============================================================================

export const Step6Results = memo(function Step6Results({ generationComplete }: Step6Props) {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-2">Resultados</h2>
        <p className="text-sm text-gray-500">Descarga y exporta el contenido generado.</p>
      </div>

      {generationComplete ? (
        <Card>
          <CardContent className="py-12 text-center">
            <CheckCircle2 className="h-16 w-16 text-green-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Generacion Completada!</h3>
            <p className="text-gray-500 mb-6">
              El contenido ha sido generado exitosamente. Puedes descargarlo desde el detalle de la
              unidad.
            </p>
            <div className="flex justify-center gap-3">
              <Button variant="outline">
                <Download className="h-4 w-4 mr-2" />
                Descargar Todo (ZIP)
              </Button>
              <Link to="/generator">
                <Button>
                  <ExternalLink className="h-4 w-4 mr-2" />
                  Ver en Generador
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      ) : (
        <Card className="border-dashed">
          <CardContent className="py-12 text-center">
            <Loader2 className="h-10 w-10 text-gray-300 mx-auto mb-3 animate-spin" />
            <p className="text-gray-500">Esperando que se complete la generacion...</p>
          </CardContent>
        </Card>
      )}
    </div>
  )
})