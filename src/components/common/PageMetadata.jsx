import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { getPageMetadata } from '../../utils/pageMetadata';

export function PageMetadata() {
  const { pathname } = useLocation();
  const { title, description } = getPageMetadata(pathname);

  useEffect(() => {
    document.title = `${title} | LabTrack`;
    document.querySelector('meta[name="description"]').content = description;
  }, [title, description]);

  return null;
}
