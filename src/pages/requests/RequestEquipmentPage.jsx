import { useLabTrack, useAuth } from '../../context/hooks';
import { cartError } from '../../utils/cart';
import { formatDate } from '../../utils/dateFormat';
import React, { useState } from 'react';
import { CartPage } from './CartPage';
import { PageHeader } from '../../components/common/PageHeader';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Send, Clock, AlertCircle, Calendar } from 'lucide-react';

export const RequestEquipmentPage = ({ quickBorrow = false }) => {
  const { user } = useAuth();
  return user?.role === 'student' && !quickBorrow ? <CartPage /> : <SingleRequestEquipmentPage quickBorrow={quickBorrow} />;
};

const SingleRequestEquipmentPage = ({ quickBorrow = false }) => {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const { user } = useAuth();
  const { equipmentList: inventoryEquipment, createRequestAction, systemSettings } = useLabTrack();
  const equipmentList = inventoryEquipment.filter(model => !quickBorrow || !model.requiresHodApproval).map(model => ({ ...model, availableQuantity: model.availableInHomeLab }));

  const userRole = user?.role || 'student';
  const isFaculty = userRole === 'faculty';

  // Consume dynamic borrowing limits set by Admin
  const maxDays = isFaculty
    ? (systemSettings?.facultyBorrowLimitDays || 30)
    : (systemSettings?.studentBorrowLimitDays || 14);

  const todayStr = new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' });
  const defaultEndStr = new Date(Date.now() + Math.min(maxDays, isFaculty ? 14 : 7) * 86400000).toISOString().split('T')[0];

  const [selectedEqId, setSelectedEqId] = useState(null);
  const [qty, setQty] = useState(1);
  const [fromDate, setFromDate] = useState(todayStr);
  const [untilDate, setUntilDate] = useState(quickBorrow ? todayStr : defaultEndStr);
  const [purpose, setPurpose] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  const selectedEq = equipmentList.find(e => String(e.id) === (selectedEqId ?? params.get('id'))) || equipmentList[0];
  const isUnavailable = !selectedEq || !selectedEq.availableQuantity;

  // Calculate requested duration in days
  const startD = new Date(fromDate);
  const endD = new Date(untilDate);
  const diffTime = endD.getTime() - startD.getTime();
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

  const isDurationValid = quickBorrow ? !!fromDate : diffDays >= 1 && diffDays <= maxDays;

  // Max selectable date based on dynamic limit
  const maxAllowedDate = fromDate ? new Date(startD.getTime() + maxDays * 86400000).toISOString().split('T')[0] : undefined;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMsg('');

    if (!selectedEq || isUnavailable || !purpose.trim()) {
      setErrorMsg('Select available equipment and enter the purpose of your request.');
      return;
    }

    if (!quickBorrow && diffDays < 1) {
      setErrorMsg('Return date must be after the required start date.');
      return;
    }

    if (!quickBorrow && diffDays > maxDays) {
      setErrorMsg(`Exceeded maximum borrowing limit! ${isFaculty ? 'Faculty' : 'Students'} are currently configured for a maximum of ${maxDays} days per checkout (${diffDays} days selected).`);
      return;
    }

    try {
      await createRequestAction({
        requesterName: user?.name || 'Portal User',
        requesterId: user?.universityId || 'STU-2024-884',
        requesterRole: userRole,
        department: user?.department || 'Engineering',
        equipmentId: selectedEq.id,
        equipmentName: selectedEq.name,
        labId: selectedEq.labId,
        labName: selectedEq.labName,
        quantity: qty,
        requiredFrom: quickBorrow ? `${fromDate}T00:00:00+05:30` : fromDate,
        requiredUntil: quickBorrow ? `${fromDate}T23:59:59+05:30` : untilDate,
        kind: quickBorrow ? 'QUICK_BORROW' : 'STANDARD',
        purpose: purpose.trim()
      });
      navigate('/requests');
    } catch (err) {
      console.error(err);
      setErrorMsg(cartError(err));
    }
  };

  return (
    <div>
      <PageHeader
        title={quickBorrow ? 'Quick Borrow Request' : 'Submit Equipment Reservation Request'}
        subtitle={quickBorrow ? 'Request equipment for one day. The lab assistant reviews and issues it; return it by the end of that day.' : `Apply for lab asset checkout. Institutional limit: ${maxDays} days max for ${isFaculty ? 'faculty' : 'students'}.`}
      />

      <div className="portal-card" style={{ maxWidth: '700px' }}>
        {/* Role limit policy banner */}
        <div
          style={{
            backgroundColor: '#eff6ff',
            border: '1px solid #bfdbfe',
            borderRadius: '6px',
            padding: '0.85rem 1rem',
            marginBottom: '1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '10px'
          }}
        >
          <Calendar size={20} color="#1d4ed8" />
          <div style={{ fontSize: '0.85rem', color: '#1e3a8a' }}>
            <strong>Institutional Checkout Policy: </strong>
            {quickBorrow ? 'Faculty only. Assistant approval is required, and equipment must be returned by 11:59 PM on the selected borrowing day. Extensions are not available.' : <>Logged in as <strong>{user?.name}</strong> ({userRole}). Your maximum configured borrowing period is <strong>{maxDays} days</strong>. If you need it longer, you can submit a digital extension from the portal later without re-scanning.</>}
          </div>
        </div>

        {errorMsg && (
          <div role="alert" className="portal-card" style={{ backgroundColor: '#fef2f2', borderColor: '#fecaca', color: '#b91c1c', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <AlertCircle size={18} />
            <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>{errorMsg}</span>
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Select Equipment</label>
            <select
              className="form-select"
              value={selectedEq?.id ?? ''}
              onChange={(e) => setSelectedEqId(e.target.value)}
            >
              {equipmentList.map(eq => (
                <option key={eq.id} value={eq.id}>
                  {eq.name} ({eq.id}) — {eq.labName} ({eq.availableQuantity > 0 ? `${eq.availableQuantity} Available` : 'Currently Unavailable'})
                </option>
              ))}
            </select>
          </div>

          {!selectedEq && <p role="status">No equipment is available to request.</p>}

          {selectedEq && isUnavailable && (
            <div className="portal-card" style={{ backgroundColor: '#fffbeb', borderColor: '#fef08a', marginBottom: '1rem' }}>
              <div style={{ color: '#b45309', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '6px' }}>
                <Clock size={16} /> Currently All Units In Use
              </div>
              <div style={{ fontSize: '0.85rem', color: '#475569', marginTop: '4px' }}>
                Wait for stock to become available before submitting a reservation.
              </div>
            </div>
          )}

          <div className="responsive-grid" style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) minmax(0, 1fr)', gap: '1rem' }}>
            <div className="form-group">
              <label className="form-label">Required From Date</label>
              <input
                type="date"
                className="form-control"
                value={fromDate}
                min={todayStr}
                onChange={(e) => setFromDate(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">{quickBorrow ? 'Return Date (same day, 11:59 PM)' : `Required Until Date (Max: ${formatDate(maxAllowedDate)})`}</label>
              <input
                type="date"
                className="form-control"
                value={quickBorrow ? fromDate : untilDate}
                disabled={quickBorrow}
                min={fromDate}
                max={maxAllowedDate}
                onChange={(e) => setUntilDate(e.target.value)}
                required
              />
            </div>
          </div>

          {/* Duration Indicator */}
          <div style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.5rem 0.75rem', backgroundColor: isDurationValid ? '#f0fdf4' : '#fef2f2', borderRadius: '6px', border: `1px solid ${isDurationValid ? '#bbf7d0' : '#fecaca'}` }}>
            <span style={{ fontSize: '0.8rem', color: isDurationValid ? '#166534' : '#991b1b', fontWeight: 600 }}>
              {quickBorrow ? 'Requested Duration: Same day only' : <>Requested Duration: <strong>{isNaN(diffDays) ? 0 : diffDays} day{diffDays === 1 ? '' : 's'}</strong> (Configured Max: {maxDays} days)</>}
            </span>
            {!isDurationValid && (
              <span style={{ fontSize: '0.75rem', color: '#dc2626', fontWeight: 700 }}>
                Exceeds Limit!
              </span>
            )}
          </div>

          <div className="form-group">
            <label className="form-label">Quantity Required</label>
            <input
              type="number"
              className="form-control"
              value={qty}
              min="1"
              max={selectedEq?.availableQuantity || 1}
              onChange={(e) => setQty(parseInt(e.target.value, 10) || 1)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Purpose / Project Title</label>
            <textarea
              className="form-control"
              rows={3}
              value={purpose}
              onChange={(e) => setPurpose(e.target.value)}
              placeholder="Provide course code, project objective, or research demonstration details"
              required
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={!isDurationValid || isUnavailable}
            style={{ width: '100%' }}
          >
            <Send size={16} /> Submit Equipment Request for Assistant Review
          </button>
        </form>
      </div>
    </div>
  );
};
