import Brand from './Brand'

export default function AuthShell({ children }) {
  return (
    <div className="auth">
      <aside className="auth-side weave">
        <Brand />
        <div>
          <h2>Upload a CSV. Get a model you can explain.</h2>
          <p>Preprocessing, training and SHAP explanations, without writing a pipeline.</p>
        </div>
      </aside>
      <main className="auth-main">
        <div className="auth-card">
          <div className="auth-mobile-brand">
            <Brand />
          </div>
          {children}
        </div>
      </main>
    </div>
  )
}
