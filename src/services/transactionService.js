import apiClient from '../api/client';

const toTransaction = (txn) => {
  // Map backend ACTIVE/RETURNED to UI Issued/Returned/Overdue
  let status = txn.status === 'ACTIVE' ? 'Issued' : (txn.status === 'RETURNED' ? 'Returned' : txn.status);
  if (status === 'Issued' && new Date(txn.due_date) < new Date()) {
    status = 'Overdue';
  }

  return {
    id: txn.id,
    requestId: txn.request_id,
    requestItemId: txn.request_item_id,
    equipmentId: txn.model_id,
    equipmentName: txn.equipment_name,
    originLab: txn.lab_name,
    unitAssetId: txn.unit_asset_id,
    borrowerId: txn.borrower_id,
    borrowerName: txn.borrower_name,
    borrowerType: txn.borrower_role?.toLowerCase(),
    isQuickBorrow: txn.is_quick_borrow,
    returnCondition: txn.return_condition,
    returnRemarks: txn.return_remarks,
    labId: txn.lab_id,
    issueDate: txn.issue_date,
    dueDate: txn.due_date,
    returnDate: txn.return_date,
    status,
    reissuedCount: txn.reissued_count,
    // Keep raw fields too
    request_id: txn.request_id,
    unit_asset_id: txn.unit_asset_id,
    borrower_id: txn.borrower_id,
    lab_id: txn.lab_id
  };
};

export const transactionService = {
  getAll: async () => {
    try {
      const response = await apiClient.get('/borrowing/transactions');
      return response.data.map(toTransaction);
    } catch (e) {
      console.error('Error fetching transactions', e);
      return [];
    }
  },

  getByBorrower: async (borrowerId) => {
    const all = await transactionService.getAll();
    return all.filter(txn => txn.borrowerId === parseInt(borrowerId) || txn.borrowerId === borrowerId);
  },

  getActiveByUnitAssetId: async (assetId) => {
    const all = await transactionService.getAll();
    return all.find(
      txn => txn.unitAssetId === assetId &&
             (txn.status === 'Issued' || txn.status === 'Overdue')
    ) || null;
  },

  issueEquipment: async ({ requestId, unitAssetId, borrowerId, dueDate }) => {
    const response = requestId == null
      ? await apiClient.post('/borrowing/walk-in', {
          asset_id: unitAssetId,
          borrower_id: borrowerId,
          due_date: new Date(dueDate).toISOString()
        })
      : await apiClient.post('/borrowing/checkout', {
          request_id: requestId,
          asset_id: unitAssetId
        });
    return toTransaction(response.data);
  },

  returnEquipment: async (transactionId, assetId, returnCondition, remarks) => {

    const response = await apiClient.post('/borrowing/return', {
      asset_id: assetId,
      condition_remarks: returnCondition ? `${returnCondition}${remarks ? ' - ' + remarks : ''}` : (remarks || null)
    });
    return response.data;
  },
};
