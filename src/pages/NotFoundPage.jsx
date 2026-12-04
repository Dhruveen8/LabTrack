import { Link } from 'react-router-dom';
import { useAuth } from '../context/hooks';

export function NotFoundPage() {
  const { isAuthenticated } = useAuth();

  return (
    <main className="portal-card standalone-panel not-found">
      <h1>Page not found</h1>
      <p>This LabTrack address may have changed or been entered incorrectly.</p>
      <Link className="btn btn-primary" to={isAuthenticated ? '/' : '/login'}>
        {isAuthenticated ? 'Back to dashboard' : 'Go to sign in'}
      </Link>
    </main>
  );
}
