import { Navigate, createBrowserRouter } from 'react-router-dom'
import App from './App'
import { ExperimentsPage } from './pages/ExperimentsPage'
import { OverviewPage } from './pages/OverviewPage'
import { SegmentsPage } from './pages/SegmentsPage'
import { StatisticalTestsPage } from './pages/StatisticalTestsPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: <OverviewPage /> },
      { path: 'experiments', element: <ExperimentsPage /> },
      { path: 'segments', element: <SegmentsPage /> },
      { path: 'statistical-tests', element: <StatisticalTestsPage /> },
      { path: '*', element: <Navigate to="/" replace /> },
    ],
  },
])
