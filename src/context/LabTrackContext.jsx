import { useAuth, useToast } from './hooks';
import React, { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { departmentService } from '../services/departmentService';
import { equipmentService } from '../services/equipmentService';
import { labService } from '../services/labService';
import { requestService } from '../services/requestService';
import { transactionService } from '../services/transactionService';
import { notificationService } from '../services/notificationService';
import { userService } from '../services/userService';
import { settingsService } from '../services/settingsService';
import { formatDate } from '../utils/dateFormat';
import { getLabInventory } from '../utils/equipmentInventory';

import { LabTrackContext } from './contextDefinitions';

export const LabTrackProvider = ({ children }) => {
  const { addToast } = useToast();
  const [departmentsList, setDepartmentsList] = useState([]);
  const [equipmentList, setEquipmentList] = useState([]);
  const [labsList, setLabsList] = useState([]);
  const [requestsList, setRequestsList] = useState([]);
  const [transfersList, setTransfersList] = useState([]);
  const [transactionsList, setTransactionsList] = useState([]);
  const [notificationsList, setNotificationsList] = useState([]);
  const [usersList, setUsersList] = useState([]);
  const [labAssignments, setLabAssignments] = useState([]);
  const labsWithInventory = useMemo(() => getLabInventory(labsList, equipmentList), [labsList, equipmentList]);
  const [systemSettings, setSystemSettings] = useState({
    studentBorrowLimitDays: 14,
    facultyBorrowLimitDays: 30,
    emailOverdueAlerts: true,
    transferAlerts: true,
    allowSelfRenewal: true
  });
  const [loadedUserId, setLoadedUserId] = useState(null);
  const refreshVersion = useRef(0);

  const { isAuthenticated, user: currentUser } = useAuth();

  // FIX: Clear all cached state on logout to prevent stale data leaking across sessions
  useEffect(() => {
    if (!isAuthenticated) {
      setLoadedUserId(null);
      setDepartmentsList([]);
      setEquipmentList([]);
      setLabsList([]);
      setRequestsList([]);
      setTransfersList([]);
      setTransactionsList([]);
      setNotificationsList([]);
      setUsersList([]);
      setLabAssignments([]);
    }
  }, [isAuthenticated]);

  const refreshData = useCallback(async () => {
    if (!isAuthenticated) return;
    const version = ++refreshVersion.current;
    try {
      const [depts, eq, labs, reqs, trfs, txns, notifs, users, settings, labAssignments] = await Promise.all([
        departmentService.getAll(),
        equipmentService.getAll(),
        labService.getAll(),
        requestService.getAllRequests(),
        requestService.getAllTransfers(),
        transactionService.getAll(),
        notificationService.getAll(),
        currentUser?.role === 'admin' ? userService.getAll() : Promise.resolve(currentUser ? [currentUser] : []),
        settingsService.get(),
        labService.getAssignments()
      ]);
      if (version !== refreshVersion.current) return;

      // Enrich requests with user/equipment/lab names for the UI
      const enrichedReqs = reqs.map(req => {
        const user = users.find(u => u.id === req.requesterId) || {};
        const eqItem = eq.find(e => e.id === req.equipmentId) || {};
        const lab = labs.find(l => l.id === req.labId) || {};
        return {
          ...req,
          requesterName: req.requesterName || user.name || 'Unknown User',
          requesterRole: req.requesterRole || user.role || 'unknown',
          equipmentName: req.equipmentName || eqItem.name || 'Unknown Equipment',
          labName: req.labName || lab.name || 'Unknown Lab',
          originLab: req.originLab || lab.name || 'Unknown Lab'
        };
      });

      // Enrich transactions with user/equipment/lab names for the UI
      const enrichedTxns = txns.map(txn => {
        const user = users.find(u => u.id === txn.borrowerId) || {};
        const req = enrichedReqs.find(r => r.id === txn.requestId) || {};
        return {
          ...txn,
          borrowerName: txn.borrowerName || user.name || 'Unknown User',
          borrowerType: txn.borrowerType || (user.role ? user.role.toLowerCase() : 'unknown'),
          equipmentId: txn.equipmentId || req.equipmentId,
          equipmentName: txn.equipmentName || req.equipmentName || 'Unknown Equipment',
          originLab: txn.originLab || req.originLab || 'Unknown Lab'
        };
      });

      setDepartmentsList(depts);
      setEquipmentList(eq);
      setLabsList(labs);
      setRequestsList(enrichedReqs);
      const enrichedTrfs = trfs.map(tr => {
        const fromLab = labs.find(l => l.id === tr.fromLabId) || {};
        const toLab = labs.find(l => l.id === tr.toLabId) || {};
        const user = users.find(u => u.id === tr.requesterId) || {};
        return {
          ...tr,
          fromLabName: fromLab.name || 'Unknown Lab',
          toLabName: toLab.name || 'Unknown Lab',
          requesterName: tr.requesterName || user.name || 'Unknown User'
        };
      });
      setTransfersList(enrichedTrfs);
      setTransactionsList(enrichedTxns);
      setNotificationsList(notifs);
      const enrichedUsers = users.map(u => {
        if (u.role && u.role.toLowerCase() === 'assistant') {
          return {
            ...u,
            assignedLabIds: labAssignments.filter(a => a.assistant_id === u.id).map(a => a.lab_id)
          };
        }
        return u;
      });
      setUsersList(enrichedUsers);
      setLabAssignments(labAssignments);
      if (settings) setSystemSettings(settings);
    } catch (err) {
      console.error('Error loading data:', err);
    } finally {
      if (version === refreshVersion.current) setLoadedUserId(currentUser.id);
    }
  }, [isAuthenticated, currentUser]);

  useEffect(() => {
    refreshData();
    return () => { refreshVersion.current += 1; };
  }, [isAuthenticated, refreshData]);

  // System Settings (Admin can modify borrowing limits)
  const updateSystemSettingsAction = async (newSettings) => {
    const updated = await settingsService.update(newSettings);
    setSystemSettings(updated);
    addToast('Institutional borrowing limits & portal settings updated', 'success');
    return updated;
  };

  // User Registration Actions (Admin can add new Lab Assistants, Faculty, Students)
  const addUser = async (userData) => {
    const newUser = await userService.create(userData);
    setUsersList(prev => [...prev, newUser]);

    // If assistant was assigned to labs during registration, update those labs
    if (newUser.role === 'assistant' && newUser.assignedLabIds && newUser.assignedLabIds.length > 0) {
      for (const labId of newUser.assignedLabIds) {
        const updatedLab = await labService.assignAssistant(labId, newUser.id, newUser.name);
        setLabsList(prev => prev.map(l => l.id === labId ? updatedLab : l));
      }
    }

    addToast(`User "${newUser.name}" (${newUser.role}) successfully registered`, 'success');
    return newUser;
  };

  // Department Actions (Admin only)
  const addDepartment = async (data) => {
    const newDept = await departmentService.create(data);
    setDepartmentsList(prev => [...prev, newDept]);
    addToast(`Department "${newDept.name}" created`, 'success');
    return newDept;
  };

  const updateDepartment = async (id, data) => {
    const updated = await departmentService.update(id, data);
    setDepartmentsList(prev => prev.map(d => d.id === id ? updated : d));
    addToast('Department updated', 'success');
    return updated;
  };

  const deleteDepartment = async (id) => {
    await departmentService.delete(id);
    setDepartmentsList(prev => prev.filter(d => d.id !== id));
    addToast('Department deleted', 'warning');
  };

  // Lab Actions (Admin creates labs & assigns assistants)
  const addLab = async (data) => {
    const newLab = await labService.create(data);
    setLabsList(prev => [...prev, newLab]);
    addToast(`Laboratory "${newLab.name}" registered`, 'success');
    return newLab;
  };

  const updateLab = async (id, data) => {
    const updated = await labService.update(id, data);
    setLabsList(prev => prev.map(lab => lab.id === id ? updated : lab));
    addToast('Laboratory details updated', 'success');
    return updated;
  };

  const deleteLab = async (id) => {
    await labService.delete(id);
    setLabsList(prev => prev.filter(lab => lab.id !== id));
    addToast('Laboratory removed', 'warning');
  };

  const assignAssistantToLab = async (labId, assistantUserId, assistantName) => {
    const updatedLab = await labService.assignAssistant(labId, assistantUserId, assistantName);
    setLabsList(prev => prev.map(lab => lab.id === labId ? updatedLab : lab));

    setLabAssignments(prev => {
      const filtered = prev.filter(a => a.lab_id !== labId);
      return [...filtered, { lab_id: labId, assistant_id: assistantUserId }];
    });

    // Update user's assignedLabIds
    const assistantUser = usersList.find(u => u.id === assistantUserId);
    if (assistantUser) {
      const currentLabs = assistantUser.assignedLabIds || [];
      const updatedLabs = currentLabs.includes(labId) ? currentLabs : [...currentLabs, labId];
      await userService.assignLabsToAssistant(assistantUserId, updatedLabs);
      setUsersList(prev => prev.map(u => u.id === assistantUserId ? { ...u, assignedLabIds: updatedLabs } : u));
    }

    addToast(`Assigned ${assistantName} to ${updatedLab.name}`, 'success');
    return updatedLab;
  };

  // Equipment Actions
  const addEquipment = async (data) => {
    const newItem = await equipmentService.create(data);
    setEquipmentList(prev => [newItem, ...prev]);

    // Admin receives equipment additions
    const notif = await notificationService.addNotification({
      title: 'New Hardware Model Added',
      message: `${newItem.name} (${newItem.quantity} unit${newItem.quantity > 1 ? 's' : ''}) registered in ${newItem.labName || 'Department Lab'}.`,
      type: 'info',
      category: 'equipment_addition',
      targetRoles: ['admin', 'assistant']
    });
    // FIX: addNotification is a no-op stub returning null — guard before appending
    if (notif) setNotificationsList(prev => [notif, ...prev]);

    addToast(`Equipment "${newItem.name}" (${newItem.quantity} unit${newItem.quantity > 1 ? 's' : ''}) registered with unique QR codes!`, 'success');
    return newItem;
  };

  const bulkAddEquipment = async (itemsList) => {
    const createdItems = await equipmentService.bulkCreate(itemsList);
    setEquipmentList(prev => [...createdItems, ...prev]);

    const totalUnits = createdItems.reduce((acc, i) => acc + (i.units ? i.units.length : i.quantity || 1), 0);

    // Admin receives bulk import notification
    const notif = await notificationService.addNotification({
      title: 'Bulk Equipment Import Completed',
      message: `Successfully imported ${createdItems.length} models (${totalUnits} total units) with generated QR codes.`,
      type: 'success',
      category: 'bulk_import',
      targetRoles: ['admin', 'assistant']
    });
    // FIX: guard null return
    if (notif) setNotificationsList(prev => [notif, ...prev]);

    addToast(`Successfully imported ${createdItems.length} equipment items with generated QR codes!`, 'success');
    return createdItems;
  };

  const bulkImportExcelEquipment = async (itemsList, labId) => {
    const response = await equipmentService.bulkImportExcel({ items: itemsList, lab_id: labId });
    // After success, we need to refresh the equipment list
    const newItems = await equipmentService.getAll();
    setEquipmentList(newItems);

    const notif = await notificationService.addNotification({
      title: 'Bulk Excel Import Completed',
      message: `Successfully imported ${response.modelsCreated} models (${response.unitsCreated} total units) via Excel.`,
      type: 'success',
      category: 'bulk_import',
      targetRoles: ['admin', 'assistant']
    });
    if (notif) {
      setNotificationsList(prev => [notif, ...prev]);
    }

    addToast(response.alreadyImported
      ? 'This batch was already imported. No additional stock was created.'
      : `Successfully imported ${response.modelsCreated} models with ${response.unitsCreated} units!`, 'success');
    return response;
  };

  const updateEquipment = async (id, data) => {
    const updated = await equipmentService.update(id, data);
    setEquipmentList(prev => prev.map(item => item.id === id ? updated : item));
    addToast('Equipment updated successfully', 'success');
    return updated;
  };

  const deleteEquipment = async (id) => {
    try {
      await equipmentService.delete(id);
      setEquipmentList(prev => prev.filter(item => item.id !== id));
      addToast('Equipment deleted', 'success');
      return true;
    } catch (error) {
      const detail = error.response?.data?.detail;
      addToast(typeof detail === 'string' ? detail : 'Could not delete equipment. Please try again.', 'error');
      return false;
    }
  };

  // Club / Event Bulk Issue Action (Admin receives this notification)
  const issueEventAction = async (eventData) => {
    const { eventName, totalQty } = eventData;

    // Call the actual API
    await requestService.createEventIssue(eventData);

    // Refresh data since bulk items were just issued out
    await refreshData();

    addToast(`Event request submitted for "${eventName}" (${totalQty} units). Awaiting lab assistant approval.`, 'success');
  };

  // Redesigned Issue Equipment Action (Single unit - Admin is excluded from single issue alerts)
  const issueEquipmentAction = async (issueData) => {
    const { requestId, equipmentId, unitAssetId, borrowerName, borrowerId, borrowerRole, labId, labName, dueDate } = issueData;

    try {
      // 1. Call checkout endpoint — this atomically marks the unit as ISSUED,
      //    the request as ISSUED, and creates the transaction record on the backend.
      const txn = await transactionService.issueEquipment({
        requestId,
        equipmentId,
        equipmentName: issueData.equipmentName,
        unitAssetId,
        borrowerName,
        borrowerId,
        borrowerRole,
        labId,
        labName,
        dueDate
      });
      setTransactionsList(prev => [txn, ...prev]);

      // 2. Refresh all data to sync UI with backend state
      //    (unit status, request status, and available quantities are already updated by checkout)
      await refreshData();

      // 3. Single item checkout alert (no-op stub; backend handles notifications)
      await notificationService.addNotification({
        title: 'Equipment Unit Handover Completed',
        message: `${issueData.equipmentName} (${unitAssetId}) issued to ${borrowerName}. Due: ${dueDate}.`,
        type: 'info',
        category: 'single_issue',
        targetRoles: ['assistant', 'student', 'faculty']
      });

      addToast(`Successfully scanned & issued unit ${unitAssetId} to ${borrowerName}`, 'success');
      return txn;
    } catch (error) {
      const detail = error.response?.data?.detail || error.message || 'Failed to issue equipment';
      addToast(detail, 'error');
      throw error;
    }
  };

  // Return Equipment Action (Single return - Assistant & Borrower only)
  const returnEquipmentAction = async (transactionId, assetId, condition, remarks) => {
    try {
      // The /return endpoint atomically marks transaction as RETURNED,
      // unit as AVAILABLE, and request as RETURNED on the backend.
      const updatedTxn = await transactionService.returnEquipment(transactionId, assetId, condition, remarks);
      setTransactionsList(prev => prev.map(t => t.id === transactionId ? updatedTxn : t));

      // Sync all lists from backend to preserve UI fields
      await refreshData();

      // Single item return alert (no-op stub; backend handles notifications)
      await notificationService.addNotification({
        title: 'Equipment Unit Restocked',
        message: `${updatedTxn?.equipmentName || 'Equipment'} (${assetId}) returned. Condition: ${condition}.`,
        type: 'success',
        category: 'single_return',
        targetRoles: ['assistant', 'student', 'faculty']
      });

      addToast('Equipment successfully verified & returned to available inventory', 'success');
      return updatedTxn;
    } catch (error) {
      const detail = error.response?.data?.detail || error.message || 'Failed to return equipment';
      addToast(detail, 'error');
      throw error;
    }
  };

  // Request Actions (Students/Faculty create, Assistant approves/rejects)
  const createRequestAction = async (data) => {
    // Ensure dates are ISO datetimes (the date input gives "2026-09-20", backend needs "2026-09-20T00:00:00")
    const enrichedData = {
      ...data,
      modelId: data.equipmentId,
      requiredFrom: data.requiredFrom ? new Date(data.requiredFrom).toISOString() : new Date().toISOString(),
      requiredUntil: data.requiredUntil ? new Date(data.requiredUntil).toISOString() : undefined
    };

    const newReq = await requestService.createRequest(enrichedData);

    // Enrich the raw backend response with display names for the UI
    const enrichedReq = {
      ...newReq,
      facultyId: newReq.faculty_id,
      facultyName: newReq.faculty_name,
      hodId: newReq.hod_id,
      hodName: newReq.hod_name,
      facultyApprovedAt: newReq.faculty_approved_at,
      hodApprovedAt: newReq.hod_approved_at,
      approvalHistory: newReq.approval_history || [],
      submittedAt: newReq.created_at,
      id: newReq.id,
      requesterId: newReq.requesterId || newReq.requester_id,
      requesterName: data.requesterName || 'Unknown User',
      requesterRole: data.requesterRole || 'unknown',
      equipmentId: newReq.equipmentId || newReq.model_id || data.equipmentId,
      equipmentName: data.equipmentName || 'Unknown Equipment',
      labId: newReq.labId || newReq.lab_id || data.labId,
      labName: data.labName || 'Unknown Lab',
      originLab: data.labName || 'Unknown Lab',
      requiredFrom: newReq.requiredFrom || newReq.required_from,
      requiredUntil: newReq.requiredUntil || newReq.required_until,
      status: newReq.status ? (newReq.status.charAt(0).toUpperCase() + newReq.status.slice(1).toLowerCase()) : 'Pending'
    };

    setRequestsList(prev => [enrichedReq, ...prev]);

    // Notification stub (backend handles notifications)
    await notificationService.addNotification({
      title: 'New Equipment Reservation Request',
      message: `${data.requesterName} submitted a request for ${data.equipmentName} (${data.labName}).`,
      type: 'info',
      category: 'single_request',
      targetRoles: ['assistant']
    });

    addToast('Equipment reservation request submitted for Assistant review', 'success');
    return enrichedReq;
  };

  const updateRequestStatusAction = async (id, status) => {
    const updated = await requestService.updateRequestStatus(id, status);
    await refreshData();
    if (status === 'Approved') {
      addToast(updated.status === 'PENDING'
        ? `Your lab items in request ${id} are approved for pickup. Other labs still have pending items.`
        : `Request ${id} approved! Ready for borrower physical pickup & QR scan.`, 'success');
    } else {
      addToast(`Request ${id} marked as ${status}`, 'info');
    }
    return updated;
  };

  // Extension / Re-issue Flow (No QR scan needed - Assistant approves digitally)
  const requestExtensionAction = async (requestId, transactionId, newDueDate, reason) => {
    const updatedReq = await requestService.createExtensionRequest(requestId, newDueDate, reason);
    await refreshData();
    addToast('Extension request submitted to Lab Assistant for approval', 'success');
    return updatedReq;
  };

  const approveExtensionAction = async (requestId, transactionId, newDueDate) => {
    // 1. Update request status to Extended (Backend also extends the transaction automatically)
    const updatedReq = await requestService.approveExtension(requestId);
    await refreshData();

    // 2. Optimistically update transaction due date directly in state
    const targetDueDate = newDueDate || updatedReq.requiredUntil || updatedReq.required_until;
    if (transactionId) {
      setTransactionsList(prev => prev.map(t => t.id === transactionId ? { ...t, dueDate: targetDueDate } : t));
    }

    addToast(`Extension approved! Due date updated to ${formatDate(targetDueDate)}. No QR re-scan needed.`, 'success');
    return updatedReq;
  };

  // Inter-Lab Transfer Actions (Admin receives inter-lab transfer notices)
  const createTransferAction = async (data) => {
    const newTrf = await requestService.createTransfer(data);
    setTransfersList(prev => [newTrf, ...prev]);

    // Notification stub (backend handles notifications)
    await notificationService.addNotification({
      title: 'Inter-Laboratory Transfer Initialized',
      message: `Transfer requested: ${data.equipmentName} from ${data.owningLab} to ${data.requestingLab}.`,
      type: 'info',
      category: 'inter_lab_transfer',
      targetRoles: ['admin', 'assistant', 'faculty']
    });

    addToast('Inter-Lab Transfer request initialized', 'success');
    return newTrf;
  };

  const updateTransferStatusAction = async (id, status) => {
    const updated = await requestService.updateTransferStatus(id, status);
    setTransfersList(prev => prev.map(t => t.id === id ? updated : t));
    addToast(`Transfer ${id} updated to ${status}`, 'info');
  };

  // Notifications
  const markNotificationRead = async (id) => {
    const updatedList = await notificationService.markAsRead(id);
    setNotificationsList(updatedList);
  };

  const markAllNotificationsRead = async () => {
    const updatedList = await notificationService.markAllAsRead();
    setNotificationsList(updatedList);
  };

  return (
    <LabTrackContext.Provider
      value={{
        departmentsList,
        equipmentList,
        labsList: labsWithInventory,
        requestsList,
        transfersList,
        transactionsList,
        notificationsList,
        usersList,
        labAssignments,
        systemSettings,
        loading: isAuthenticated && loadedUserId !== currentUser.id,
        refreshData,
        updateSystemSettingsAction,
        addUser,
        addDepartment,
        updateDepartment,
        deleteDepartment,
        addLab,
        updateLab,
        deleteLab,
        assignAssistantToLab,
        addEquipment,
        bulkAddEquipment,
        bulkImportExcelEquipment,
        updateEquipment,
        deleteEquipment,
        issueEventAction,
        issueEquipmentAction,
        returnEquipmentAction,
        createRequestAction,
        updateRequestStatusAction,
        requestExtensionAction,
        approveExtensionAction,
        createTransferAction,
        updateTransferStatusAction,
        markNotificationRead,
        markAllNotificationsRead
      }}
    >
      {children}
    </LabTrackContext.Provider>
  );
};
