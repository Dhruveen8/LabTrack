import { matchPath } from 'react-router-dom';

const pages = [
  ['/login', 'Sign in', 'Sign in to your LabTrack university account.'],
  ['/register', 'Register', 'Create a LabTrack account with your university details.'],
  ['/admin/dashboard', 'Admin dashboard', 'Review institutional inventory and borrowing activity.'],
  ['/assistant/dashboard', 'Lab assistant dashboard', 'Review your assigned labs and equipment handovers.'],
  ['/faculty/dashboard', 'Faculty dashboard', 'Manage equipment borrowing and approval requests.'],
  ['/student/dashboard', 'Student dashboard', 'Review your equipment requests and active loans.'],
  ['/equipment', 'Equipment inventory', 'Manage equipment models and individual asset records.'],
  ['/equipment/add', 'Add equipment', 'Register equipment in the laboratory inventory.'],
  ['/equipment/:id', 'Equipment details', 'View equipment information and individual unit availability.'],
  ['/browse-equipment', 'Browse equipment', 'Find equipment available through university laboratories.'],
  ['/issue-equipment', 'Issue equipment', 'Verify and record equipment handovers.'],
  ['/return-equipment', 'Return equipment', 'Record returned equipment and verify its condition.'],
  ['/event-issue', 'Event equipment requests', 'Submit and manage equipment requests for events.'],
  ['/bulk-import', 'Bulk inventory import', 'Import equipment records from a spreadsheet.'],
  ['/quick-borrow', 'Quick borrow', 'Submit a short-term faculty equipment request.'],
  ['/labs', 'Laboratories', 'View university labs and their equipment inventory.'],
  ['/requests', 'Borrowing requests', 'Review and track laboratory equipment requests.'],
  ['/cart', 'Equipment cart', 'Review selected equipment before submitting a borrowing request.'],
  ['/request-equipment', 'Request equipment', 'Submit a new laboratory equipment request.'],
  ['/extend-request/:transactionId', 'Extend a loan', 'Request more time to return borrowed equipment.'],
  ['/inter-lab-transfers', 'Inter-lab transfers', 'Submit and review transfers between laboratories.'],
  ['/transactions', 'Transactions', 'Review equipment issue and return history.'],
  ['/reports', 'Reports and analytics', 'Review borrowing trends and laboratory utilization.'],
  ['/smart-procurement', 'Smart procurement', 'Review inventory purchasing recommendations.'],
  ['/users', 'User management', 'Manage LabTrack accounts and laboratory assignments.'],
  ['/notifications', 'Notifications', 'Review updates about your LabTrack activity.'],
  ['/profile', 'Profile', 'View your university account information.'],
  ['/settings', 'Portal settings', 'Manage institutional borrowing limits and portal preferences.'],
  ['/', 'University equipment portal', 'Access the LabTrack laboratory equipment management portal.'],
];

export function getPageMetadata(pathname) {
  const [, title, description] = pages.find(([path]) => matchPath(path, pathname))
    ?? ['*', 'Page not found', 'The requested LabTrack page could not be found.'];
  return { title, description };
}
