import { Link, matchPath, useLocation } from 'react-router-dom';
import { ChevronRight, Home } from 'lucide-react';
import { useAuth } from '../../context/hooks';
import { getPageMetadata } from '../../utils/pageMetadata';

export function Breadcrumb() {
  const { pathname } = useLocation();
  const { user } = useAuth();
  const managesInventory = user?.role === 'admin' || user?.role === 'assistant';
  let parent;

  if (matchPath('/equipment/:id', pathname)) {
    parent = managesInventory ? '/equipment' : '/browse-equipment';
  } else if (matchPath('/extend-request/:transactionId', pathname)) {
    parent = '/requests';
  }

  return (
    <nav aria-label="Breadcrumb" className="portal-breadcrumb">
      <ol>
        <li>
          <Link to="/"><Home size={14} aria-hidden="true" /> Portal home</Link>
        </li>
        {parent && (
          <li>
            <ChevronRight size={14} aria-hidden="true" />
            <Link to={parent}>{getPageMetadata(parent).title}</Link>
          </li>
        )}
        <li>
          <ChevronRight size={14} aria-hidden="true" />
          <span aria-current="page">{getPageMetadata(pathname).title}</span>
        </li>
      </ol>
    </nav>
  );
}
