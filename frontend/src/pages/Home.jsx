import { Link } from 'react-router-dom'
import Brand from '../components/Brand'
import PipelineArt from '../components/PipelineArt'
import { useAuth } from '../context/AuthContext'
import useTitle from '../lib/useTitle'

const FEATURES = [
  {
    title: 'Bring a CSV',
    body: 'Upload a dataset and pick the column you want to predict. Loomi works out whether it is a classification or a regression problem.',
  },
  {
    title: 'Preprocessing is set up for you',
    body: 'Missing values, categorical encoding and scaling start from sensible per-column defaults, and you can adjust them before training.',
  },
  {
    title: 'Training runs in the background',
    body: 'Start a run and close the tab. The job keeps going on the server and the result is there when you come back.',
  },
  {
    title: 'See why the model decided',
    body: 'SHAP explanations show which features pushed a prediction up or down, so the model is not a black box.',
  },
]

export default function Home() {
  useTitle('')
  const { isAuthenticated } = useAuth()

  return (
    <>
      <header className="container nav">
        <Brand />
        <nav className="nav-links">
          {isAuthenticated ? (
            <Link to="/dashboard" className="btn btn-primary btn-sm">
              Open dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="btn btn-text btn-sm">
                Log in
              </Link>
              <Link to="/signup" className="btn btn-primary btn-sm">
                Create account
              </Link>
            </>
          )}
        </nav>
      </header>

      <main className="container">
        <section className="hero">
          <div>
            <h1>Train a model without writing the pipeline.</h1>
            <p className="lead">
              Loomi turns a CSV into a trained, explained machine learning model. No code, no notebooks.
            </p>
            <div className="hero-actions">
              <Link to={isAuthenticated ? '/dashboard' : '/signup'} className="btn btn-primary">
                {isAuthenticated ? 'Open dashboard' : 'Create account'}
              </Link>
              {!isAuthenticated && (
                <Link to="/login" className="btn btn-ghost">
                  Log in
                </Link>
              )}
            </div>
          </div>
          <PipelineArt />
        </section>

        <section className="features">
          <h2>The boring parts of ML, handled.</h2>
          <ul className="feature-list">
            {FEATURES.map((f) => (
              <li key={f.title}>
                <h3>{f.title}</h3>
                <p>{f.body}</p>
              </li>
            ))}
          </ul>
        </section>

        {!isAuthenticated && (
          <section className="cta weave">
            <h2>Train your first model today.</h2>
            <Link to="/signup" className="btn btn-light">
              Create account
            </Link>
          </section>
        )}
      </main>

      <footer className="footer">
        <div className="container">© {new Date().getFullYear()} Loomi</div>
      </footer>
    </>
  )
}
